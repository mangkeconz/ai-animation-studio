import bpy
import hashlib
import json
import math
import os
import re
from collections import defaultdict
from pathlib import Path
from mathutils import Vector


SCRIPT_PATH = Path(__file__).resolve()
REPOSITORY_ROOT = SCRIPT_PATH.parents[2]
SOURCE = Path(os.environ.get(
    "MANG_KECON_V003_BLEND",
    str(REPOSITORY_ROOT / "characters" / "main-character" / "production" /
        "source" / "Mang_Kecon_Refined_v003.blend"),
)).resolve()
OUTPUT = Path(os.environ.get(
    "MANG_KECON_AUDIT_OUTPUT",
    str(REPOSITORY_ROOT / "characters" / "main-character" / "production" /
        "audit-v003-structure.json"),
)).resolve()
NEAR_DISTANCE = 0.025
REPLACE_OWN_REPORT = os.environ.get("MANG_KECON_AUDIT_REPLACE_OWN_REPORT") == "1"


def fail(message):
    raise RuntimeError(message)


if not SOURCE.is_file():
    fail("v003 Blender file not found: {}".format(SOURCE))
if OUTPUT.exists():
    if not REPLACE_OWN_REPORT:
        fail("Refusing to overwrite existing audit report: {}".format(OUTPUT))
    with OUTPUT.open("r", encoding="utf-8") as existing_file:
        existing_report = json.load(existing_file)
    existing_audit = existing_report.get("audit", {})
    if (
        existing_audit.get("source_file") != str(SOURCE)
        or existing_audit.get("output_file") != str(OUTPUT)
        or existing_audit.get("read_only") is not True
        or existing_audit.get("blend_save_performed") is not False
    ):
        fail("Existing report does not match this audit; refusing to replace it.")

bpy.ops.wm.open_mainfile(filepath=str(SOURCE))


def vec(values):
    return [round(float(value), 6) for value in values]


def local_bounds(obj):
    corners = [Vector(corner) for corner in obj.bound_box]
    minimum = [min(corner[axis] for corner in corners) for axis in range(3)]
    maximum = [max(corner[axis] for corner in corners) for axis in range(3)]
    return {"min": vec(minimum), "max": vec(maximum)}


def world_bounds(obj):
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    minimum = [min(corner[axis] for corner in corners) for axis in range(3)]
    maximum = [max(corner[axis] for corner in corners) for axis in range(3)]
    return {"min": vec(minimum), "max": vec(maximum)}


def material_record(material):
    record = {
        "name": material.name,
        "diffuse_color_rgba": vec(material.diffuse_color),
        "base_color_rgba": None,
        "base_color_is_linked": None,
        "roughness": None,
        "roughness_is_linked": None,
        "use_nodes": bool(material.use_nodes),
    }
    if material.use_nodes and material.node_tree:
        bsdf = material.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            base_color = bsdf.inputs.get("Base Color")
            roughness = bsdf.inputs.get("Roughness")
            if base_color:
                record["base_color_rgba"] = vec(base_color.default_value)
                record["base_color_is_linked"] = bool(base_color.is_linked)
            if roughness:
                record["roughness"] = round(float(roughness.default_value), 6)
                record["roughness_is_linked"] = bool(roughness.is_linked)
    return record


def modifier_record(modifier):
    record = {
        "name": modifier.name,
        "type": modifier.type,
        "show_viewport": bool(modifier.show_viewport),
        "show_render": bool(modifier.show_render),
    }
    for attribute in ("width", "segments", "limit_method", "keep_sharp",
                      "thresh", "strength", "levels", "render_levels"):
        if hasattr(modifier, attribute):
            value = getattr(modifier, attribute)
            if isinstance(value, (str, int, float, bool)):
                record[attribute] = value
    return record


def object_materials(obj):
    materials = []
    for slot in obj.material_slots:
        materials.append(material_record(slot.material) if slot.material else None)
    return materials


def normalized(value):
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def object_tokens(obj):
    names = [obj.name]
    if hasattr(obj.data, "name"):
        names.append(obj.data.name)
    return normalized(" ".join(names))


def get_name_materials(obj):
    return [slot.material.name for slot in obj.material_slots if slot.material]


def identify(obj):
    names = object_tokens(obj)
    materials = normalized(" ".join(get_name_materials(obj)))
    categories = {}

    hair_reasons = []
    if re.search(r"\b(hair|fringe|bangs?)\b", names):
        hair_reasons.append("object_or_data_name")
    if re.search(r"\b(hair|hairline)\b", materials):
        hair_reasons.append("material_name")
    if hair_reasons:
        categories["hair"] = hair_reasons

    if re.search(r"\b(head|skull|cranium)\b", names):
        categories["head"] = ["object_or_data_name"]
    if re.search(r"\b(face|eye|brow|eyebrow|nose|mouth|moustache|mustache|goatee|beard|cheek)\b", names):
        categories["face"] = ["object_or_data_name"]
    if re.search(r"\bear\b", names):
        categories["ear"] = ["object_or_data_name"]
    if re.search(r"\bneck\b", names):
        categories["neck"] = ["object_or_data_name"]
    if re.search(r"\bcollar\b", names):
        categories["collar"] = ["object_or_data_name"]

    return categories


def overlap_metrics(first, second):
    minimum_a, maximum_a = first["min"], first["max"]
    minimum_b, maximum_b = second["min"], second["max"]
    overlap = [
        max(0.0, min(maximum_a[axis], maximum_b[axis]) -
            max(minimum_a[axis], minimum_b[axis]))
        for axis in range(3)
    ]
    gaps = [
        max(0.0, minimum_b[axis] - maximum_a[axis],
            minimum_a[axis] - maximum_b[axis])
        for axis in range(3)
    ]
    distance = math.sqrt(sum(gap * gap for gap in gaps))
    intersects = all(
        min(maximum_a[axis], maximum_b[axis]) >=
        max(minimum_a[axis], minimum_b[axis])
        for axis in range(3)
    )
    return {
        "aabb_intersects_or_touches": intersects,
        "aabb_overlap_dimensions": vec(overlap),
        "aabb_axis_gaps": vec(gaps),
        "aabb_distance": round(distance, 6),
        "within_near_distance": distance <= NEAR_DISTANCE,
    }


def rectangle_union_area(rectangles):
    if not rectangles:
        return 0.0
    x_edges = sorted(set(edge for rectangle in rectangles
                         for edge in (rectangle[0], rectangle[1])))
    area = 0.0
    for index in range(len(x_edges) - 1):
        left, right = x_edges[index], x_edges[index + 1]
        if right <= left:
            continue
        intervals = sorted(
            (rectangle[2], rectangle[3])
            for rectangle in rectangles
            if rectangle[0] < right and rectangle[1] > left
        )
        if not intervals:
            continue
        covered = 0.0
        start, end = intervals[0]
        for next_start, next_end in intervals[1:]:
            if next_start <= end:
                end = max(end, next_end)
            else:
                covered += end - start
                start, end = next_start, next_end
        covered += end - start
        area += (right - left) * covered
    return area


collections = []
collection_parents = defaultdict(list)
for parent in bpy.data.collections:
    for child in parent.children:
        collection_parents[child.name].append(parent.name)
for collection in sorted(bpy.data.collections, key=lambda item: item.name.lower()):
    collections.append({
        "name": collection.name,
        "parents": sorted(collection_parents[collection.name]),
        "children": sorted(child.name for child in collection.children),
        "direct_object_names": sorted(obj.name for obj in collection.objects),
    })

objects_by_name = {}
object_records = []
classifications = {}
world_bounds_by_name = {}
for obj in sorted(bpy.data.objects, key=lambda item: item.name.lower()):
    objects_by_name[obj.name] = obj
    categories = identify(obj)
    classifications[obj.name] = categories
    bounds = world_bounds(obj)
    world_bounds_by_name[obj.name] = bounds
    mesh_counts = None
    if obj.type == "MESH":
        mesh_counts = {
            "vertices": len(obj.data.vertices),
            "edges": len(obj.data.edges),
            "polygons": len(obj.data.polygons),
        }
    object_records.append({
        "name": obj.name,
        "type": obj.type,
        "data_name": obj.data.name if obj.data else None,
        "collections": sorted(collection.name for collection in obj.users_collection),
        "dimensions": vec(obj.dimensions),
        "location": vec(obj.location),
        "rotation_euler_radians": vec(obj.rotation_euler),
        "scale": vec(obj.scale),
        "bounding_box_local": local_bounds(obj),
        "bounding_box_world": bounds,
        "material_slots": object_materials(obj),
        "modifiers": [modifier_record(modifier) for modifier in obj.modifiers],
        "mesh_counts": mesh_counts,
        "parent": obj.parent.name if obj.parent else None,
        "children": sorted(child.name for child in obj.children),
        "identification_candidates": categories,
    })

hair_objects = [
    obj for obj in bpy.data.objects
    if "hair" in classifications[obj.name]
]
head_objects = [
    obj for obj in bpy.data.objects
    if "head" in classifications[obj.name]
]
face_objects = [
    obj for obj in bpy.data.objects
    if "face" in classifications[obj.name]
]
ear_objects = [
    obj for obj in bpy.data.objects
    if "ear" in classifications[obj.name]
]
neck_objects = [
    obj for obj in bpy.data.objects
    if "neck" in classifications[obj.name]
]
collar_objects = [
    obj for obj in bpy.data.objects
    if "collar" in classifications[obj.name]
]

primary_head = next(
    (obj for obj in head_objects if obj.type == "MESH"),
    None,
)

if primary_head:
    head_bounds = world_bounds_by_name[primary_head.name]
    head_min, head_max = head_bounds["min"], head_bounds["max"]
    head_center = [(head_min[i] + head_max[i]) / 2.0 for i in range(3)]
    head_size = [head_max[i] - head_min[i] for i in range(3)]
else:
    head_bounds = None
    head_center = None
    head_size = None


def hair_region(obj):
    tokens = object_tokens(obj)
    if re.search(r"\b(rear|back|nape)\b", tokens):
        return {"region": "rear", "basis": "name"}
    if re.search(r"\b(front|fringe|bang)\b", tokens):
        return {"region": "front", "basis": "name"}
    if re.search(r"\b(top|crown|cap)\b", tokens):
        return {"region": "top_or_cap", "basis": "name"}
    if re.search(r"\b(side|temple)\b", tokens):
        return {"region": "side", "basis": "name"}
    if head_center and head_size:
        bounds = world_bounds_by_name[obj.name]
        low, high = bounds["min"], bounds["max"]
        center = [(low[i] + high[i]) / 2.0 for i in range(3)]
        if center[2] > head_center[2] + head_size[2] * 0.25:
            return {"region": "top_or_cap", "basis": "position_relative_to_head_bbox"}
        if center[1] < head_min[1] + head_size[1] * 0.25:
            return {"region": "front", "basis": "position_relative_to_head_bbox"}
        if center[1] > head_max[1] - head_size[1] * 0.25:
            return {"region": "rear", "basis": "position_relative_to_head_bbox"}
        if center[0] < head_center[0] - head_size[0] * 0.15:
            return {"region": "left_side_likely", "basis": "position_relative_to_head_bbox"}
        if center[0] > head_center[0] + head_size[0] * 0.15:
            return {"region": "right_side_likely", "basis": "position_relative_to_head_bbox"}
    return {"region": "unclassified", "basis": "no_matching_name_or_bbox_rule"}


hair_candidates = []
for obj in hair_objects:
    hair_candidates.append({
        "name": obj.name,
        "type": obj.type,
        "collections": sorted(collection.name for collection in obj.users_collection),
        "identification_reasons": classifications[obj.name]["hair"],
        "probable_region": hair_region(obj),
        "material_names": get_name_materials(obj),
        "dimensions": vec(obj.dimensions),
        "location": vec(obj.location),
        "bounding_box_world": world_bounds_by_name[obj.name],
        "modifiers": [modifier_record(modifier) for modifier in obj.modifiers],
        "mesh_counts": {
            "vertices": len(obj.data.vertices),
            "edges": len(obj.data.edges),
            "polygons": len(obj.data.polygons),
        } if obj.type == "MESH" else None,
    })

hair_material_names = sorted({
    material.name
    for obj in hair_objects
    for material in (slot.material for slot in obj.material_slots)
    if material
})
head_related_objects = head_objects + face_objects + ear_objects + neck_objects
head_material_names = sorted({
    material.name
    for obj in head_related_objects
    for material in (slot.material for slot in obj.material_slots)
    if material
})
materials_by_name = {material.name: material for material in bpy.data.materials}

focus_objects = {}
for obj in hair_objects + head_related_objects:
    focus_objects[obj.name] = obj

proximity_pairs = []
for first_index, first in enumerate(sorted(focus_objects.values(), key=lambda item: item.name.lower())):
    for second in sorted(focus_objects.values(), key=lambda item: item.name.lower())[first_index + 1:]:
        metrics = overlap_metrics(
            world_bounds_by_name[first.name],
            world_bounds_by_name[second.name],
        )
        if metrics["aabb_intersects_or_touches"] or metrics["within_near_distance"]:
            proximity_pairs.append({
                "object_a": first.name,
                "object_b": second.name,
                "categories_a": classifications[first.name],
                "categories_b": classifications[second.name],
                **metrics
            })

rear_hair_objects = [
    obj for obj in hair_objects
    if hair_region(obj)["region"] == "rear"
]
side_hair_objects = [
    obj for obj in hair_objects
    if hair_region(obj)["region"] in {"side", "left_side_likely", "right_side_likely"}
]
rear_side_relationships = []
for rear_obj in rear_hair_objects:
    for side_obj in side_hair_objects:
        metrics = overlap_metrics(
            world_bounds_by_name[rear_obj.name],
            world_bounds_by_name[side_obj.name],
        )
        rear_side_relationships.append({
            "rear_candidate": rear_obj.name,
            "side_candidate": side_obj.name,
            **metrics,
        })
rear_side_join_candidates = [
    relation for relation in rear_side_relationships
    if relation["aabb_axis_gaps"][0] <= NEAR_DISTANCE
    and relation["aabb_axis_gaps"][2] <= NEAR_DISTANCE
]

rear_coverage = {
    "calculated": False,
    "basis": "world-space axis-aligned bounding boxes only",
    "front_axis_from_v003_render_cameras": "-Y",
    "rear_axis_from_v003_render_cameras": "+Y",
    "rear_hair_object_names": [obj.name for obj in rear_hair_objects],
    "projected_xz_coverage_fraction_estimate": None,
    "rear_plane": None,
    "warning": "Bounding-box projection is not a mesh-surface or rendered occlusion test."
}
if primary_head:
    rear_plane = head_max[1]
    rectangles = []
    for obj in rear_hair_objects:
        bounds = world_bounds_by_name[obj.name]
        low, high = bounds["min"], bounds["max"]
        if high[1] < rear_plane - 0.015:
            continue
        x0, x1 = max(low[0], head_min[0]), min(high[0], head_max[0])
        z0, z1 = max(low[2], head_min[2]), min(high[2], head_max[2])
        if x1 > x0 and z1 > z0:
            rectangles.append((x0, x1, z0, z1))
    head_projected_area = head_size[0] * head_size[2]
    covered_area = rectangle_union_area(rectangles)
    rear_coverage.update({
        "calculated": True,
        "rear_plane": round(rear_plane, 6),
        "projected_xz_coverage_fraction_estimate": round(
            covered_area / head_projected_area, 6
        ) if head_projected_area > 0 else None,
        "head_bbox_world": head_bounds,
        "contributing_objects": len(rectangles),
    })

hair_union = None
hair_envelope_vs_head = None
if hair_objects:
    hair_bounds = [world_bounds_by_name[obj.name] for obj in hair_objects]
    hair_min = [min(bounds["min"][axis] for bounds in hair_bounds) for axis in range(3)]
    hair_max = [max(bounds["max"][axis] for bounds in hair_bounds) for axis in range(3)]
    hair_union = {
        "min": vec(hair_min),
        "max": vec(hair_max),
        "dimensions": vec([hair_max[i] - hair_min[i] for i in range(3)]),
    }
    if primary_head and head_size:
        hair_envelope_vs_head = {
            "hair_top_above_head_bbox_m": round(hair_max[2] - head_max[2], 6),
            "hair_top_above_head_bbox_fraction_of_head_height": round(
                (hair_max[2] - head_max[2]) / head_size[2], 6
            ) if head_size[2] else None,
            "hair_width_to_head_width_ratio": round(
                hair_union["dimensions"][0] / head_size[0], 6
            ) if head_size[0] else None,
            "bbox_only_warning": "These dimensions do not determine whether the hairstyle looks intentional; compare silhouette with approved reference.",
        }

attention = []
if not primary_head:
    attention.append(
        "No mesh with a head-like object/data name was found; verify head identification manually."
    )
if not rear_hair_objects:
    attention.append(
        "No hair candidate was classified as rear by name or bbox position; inspect rear coverage manually."
    )
if primary_head and rear_coverage["projected_xz_coverage_fraction_estimate"] is not None:
    fraction = rear_coverage["projected_xz_coverage_fraction_estimate"]
    if fraction < 0.95:
        attention.append(
            "Rear-hair AABB projection covers only {:.1%} of the head XZ bbox; inspect remaining exposed areas in a back render.".format(fraction)
        )
    else:
        attention.append(
            "Rear-hair AABB projection covers {:.1%} of the head XZ bbox; this does not prove surface coverage or hide intersections.".format(fraction)
        )
for pair in proximity_pairs:
    if pair["aabb_intersects_or_touches"]:
        categories = pair["categories_a"].keys() | pair["categories_b"].keys()
        if "hair" in categories and ("head" in categories or "ear" in categories):
            attention.append(
                "AABB overlap between {} and {} is a potential intersection/coverage relationship, not proof of mesh penetration.".format(
                    pair["object_a"], pair["object_b"]
                )
            )
rear_side_gaps = [
    relation for relation in rear_side_relationships
    if not relation["within_near_distance"]
]
if rear_side_join_candidates:
    attention.append(
        "Rear cap/layer/connector candidates have XZ-adjacent AABBs with side hair: {}. This supports a bbox connection, not proof of continuous surfaces.".format(
            ", ".join(sorted({
                "{} <-> {}".format(item["rear_candidate"], item["side_candidate"])
                for item in rear_side_join_candidates
            }))
        )
    )
if rear_side_gaps:
    attention.append(
        "{} of {} rear/side AABB pair combinations are more than {:.3f} m apart; many pairs are not expected to be direct neighbors. Check XZ-adjacent pairs and oblique renders for actual seam gaps.".format(
            len(rear_side_gaps), len(rear_side_relationships), NEAR_DISTANCE
        )
    )
if hair_union and primary_head and head_size:
    ratios = [
        hair_union["dimensions"][0] / head_size[0] if head_size[0] else None,
        hair_union["dimensions"][2] / head_size[2] if head_size[2] else None,
    ]
    attention.append(
        "Hair-union width/head-bbox width ratio: {}; height ratio: {}. Whether either is visually excessive requires render review.".format(
            round(ratios[0], 4) if ratios[0] is not None else None,
            round(ratios[1], 4) if ratios[1] is not None else None,
        )
    )

if not any(obj.type == "CAMERA" for obj in bpy.data.objects):
    attention.append(
        "No camera object is present in the saved scene; reproducible render verification requires a camera setup."
    )
if not any(obj.type == "LIGHT" for obj in bpy.data.objects):
    attention.append(
        "No light object is present in the saved scene; inspect render lighting separately."
    )

parent_child_relationships = [
    {
        "parent": obj.name,
        "children": sorted(child.name for child in obj.children),
    }
    for obj in sorted(bpy.data.objects, key=lambda item: item.name.lower())
    if obj.children
]

report = {
    "audit": {
        "schema": "mang-kecon-v003-structure-audit-v1",
        "source_file": str(SOURCE),
        "output_file": str(OUTPUT),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "blender_version": bpy.app.version_string,
        "read_only": True,
        "blend_save_performed": False,
        "identification_is_heuristic": True,
        "bbox_warning": "AABB proximity and overlap cannot prove actual mesh intersection, visual coverage, or a gap hidden by occlusion.",
    },
    "summary": {
        "collection_count": len(bpy.data.collections),
        "object_count": len(bpy.data.objects),
        "object_type_counts": {
            object_type: sum(1 for obj in bpy.data.objects if obj.type == object_type)
            for object_type in sorted({obj.type for obj in bpy.data.objects})
        },
        "mesh_object_count": sum(1 for obj in bpy.data.objects if obj.type == "MESH"),
        "hair_candidate_names": [obj.name for obj in hair_objects],
        "head_candidate_names": [obj.name for obj in head_objects],
        "face_candidate_names": [obj.name for obj in face_objects],
        "ear_candidate_names": [obj.name for obj in ear_objects],
        "neck_candidate_names": [obj.name for obj in neck_objects],
        "collar_candidate_names": [obj.name for obj in collar_objects],
        "hair_material_names": hair_material_names,
        "head_related_material_names": head_material_names,
        "hair_modifier_names": sorted({
            modifier.name
            for obj in hair_objects
            for modifier in obj.modifiers
        }),
    },
    "collections": collections,
    "objects": object_records,
    "parent_child_relationships": parent_child_relationships,
    "hair_analysis": {
        "candidate_objects": hair_candidates,
        "hair_union_bbox_world": hair_union,
        "hair_envelope_vs_head_bbox": hair_envelope_vs_head,
        "rear_coverage_bbox_estimate": rear_coverage,
        "head_objects": [
            {"name": obj.name, "type": obj.type,
             "bounding_box_world": world_bounds_by_name[obj.name]}
            for obj in head_objects
        ],
        "hair_materials": [
            material_record(materials_by_name[name])
            for name in hair_material_names
        ],
        "head_related_materials": [
            material_record(materials_by_name[name])
            for name in head_material_names
        ],
        "bbox_proximity_pairs": proximity_pairs,
        "rear_side_bbox_relationships": rear_side_relationships,
        "rear_side_xz_adjacent_bbox_pairs": rear_side_join_candidates,
        "rear_side_bbox_pair_combinations_over_near_distance": len(rear_side_gaps),
        "visual_checks_required": [
            "Confirm rear surface occlusion from back and oblique views.",
            "Inspect actual mesh intersections and gaps between rear and side hair; AABB overlap alone is inconclusive.",
            "Compare hair silhouette height and width against the approved reference sheet.",
        ],
        "reconstruction_recommendations": [
            "Keep the Head mesh unchanged and use its audited world-space bbox as the fit envelope: X [{:.6f}, {:.6f}], Y rear plane {:.6f}, Z [{:.6f}, {:.6f}] m.".format(
                head_min[0], head_max[0], head_max[1], head_min[2], head_max[2]
            ) if primary_head else
            "Identify and approve the head fit envelope manually before adjusting hair."
        ] + [
            "Reposition or rebuild only the independent rear-hair meshes so their rear-view XZ projection covers the head bbox, with controlled overlap into the existing side-hair meshes.",
            "Avoid moving the current layers upward as a group: the current rear-hair projection estimate is {:.1%}; check the upper, middle, and lower rear silhouette from back and oblique renders after fitting.".format(
                rear_coverage["projected_xz_coverage_fraction_estimate"] or 0.0
            ),
            "Use mesh-level intersection checks or Blender visual inspection to distinguish intentional embedded overlap from protrusion; AABB intersections alone cannot diagnose penetration.",
        ],
    },
    "structural_attention": attention,
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w" if REPLACE_OWN_REPORT else "x", encoding="utf-8") as report_file:
    json.dump(report, report_file, indent=2, ensure_ascii=False)
    report_file.write("\n")

print("MANG_KECON_V003_STRUCTURE_AUDIT")
print("Source: {}".format(SOURCE))
print("JSON: {}".format(OUTPUT))
print("Blender: {}".format(bpy.app.version_string))
print("Total collections: {}".format(report["summary"]["collection_count"]))
print("Total objects: {}".format(report["summary"]["object_count"]))
print("Total mesh objects: {}".format(report["summary"]["mesh_object_count"]))
print("Hair candidates: {}".format(", ".join(report["summary"]["hair_candidate_names"]) or "(none)"))
print("Head candidates: {}".format(", ".join(report["summary"]["head_candidate_names"]) or "(none)"))
print("Face candidates: {}".format(", ".join(report["summary"]["face_candidate_names"]) or "(none)"))
print("Ear candidates: {}".format(", ".join(report["summary"]["ear_candidate_names"]) or "(none)"))
print("Neck candidates: {}".format(", ".join(report["summary"]["neck_candidate_names"]) or "(none)"))
print("Hair materials: {}".format(", ".join(hair_material_names) or "(none)"))
print("Hair modifiers: {}".format(", ".join(report["summary"]["hair_modifier_names"]) or "(none)"))
print("Structural attention:")
for item in attention:
    print("- {}".format(item))
