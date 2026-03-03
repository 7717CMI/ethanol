import json
import random

random.seed(42)

years = list(range(2021, 2034))
year_strs = [str(y) for y in years]

# Total India Ethanol Market (USD Million)
# Starting at ~3200 in 2021, growing to ~9500 by 2033 (~9.5% CAGR)
total_value_base = [3200, 3520, 3870, 4260, 4690, 5160, 5680, 6250, 6880, 7570, 8330, 9160, 9500]

# Total India Ethanol Market (Million Liters)
total_volume_base = [4800, 5280, 5810, 6390, 7030, 7730, 8500, 9350, 10290, 11320, 12450, 13700, 14250]

def make_year_dict(values):
    """Create {year: value} dict with proper rounding"""
    return {year_strs[i]: round(values[i], 1) for i in range(len(years))}

def split_values(total_list, shares):
    """Split total values by percentage shares. shares is a dict of name: percentage"""
    result = {}
    names = list(shares.keys())
    for name in names[:-1]:
        result[name] = [round(total_list[i] * shares[name] / 100, 1) for i in range(len(total_list))]
    # Last item gets remainder to ensure sum matches
    last_name = names[-1]
    result[last_name] = [round(total_list[i] - sum(result[n][i] for n in names[:-1]), 1) for i in range(len(total_list))]
    return result

def split_children(parent_list, shares):
    """Split parent values into children. Last child gets remainder."""
    return split_values(parent_list, shares)

def generate_segment_data(total_val, total_vol):
    """Generate all segment data for a given geography's total values"""
    data_value = {}
    data_volume = {}

    # ===== BY TYPE (flat) =====
    type_shares = {
        "Denatured Ethanol": 30,
        "Completely Denatured Ethanol (CDE)": 22,
        "Specially Denatured Ethanol (SDE)": 28,
        "Undenatured Ethanol": 20
    }
    type_val = split_values(total_val, type_shares)
    type_vol = split_values(total_vol, type_shares)
    data_value["By Type"] = {k: make_year_dict(v) for k, v in type_val.items()}
    data_volume["By Type"] = {k: make_year_dict(v) for k, v in type_vol.items()}

    # ===== BY SOURCE (hierarchical) =====
    source_top_shares = {"Natural": 78, "Synthetic": 22}
    source_top_val = split_values(total_val, source_top_shares)
    source_top_vol = split_values(total_vol, source_top_shares)

    natural_child_shares = {
        "Sugarcane": 38,
        "Corn": 22,
        "Wheat": 15,
        "Barley": 8,
        "Potatoes": 10,
        "Cassava": 7
    }
    synthetic_child_shares = {
        "Ethylene": 62,
        "Petroleum-based feedstocks": 38
    }

    nat_children_val = split_children(source_top_val["Natural"], natural_child_shares)
    nat_children_vol = split_children(source_top_vol["Natural"], natural_child_shares)
    syn_children_val = split_children(source_top_val["Synthetic"], synthetic_child_shares)
    syn_children_vol = split_children(source_top_vol["Synthetic"], synthetic_child_shares)

    source_val = {"Natural": make_year_dict(source_top_val["Natural"])}
    source_vol = {"Natural": make_year_dict(source_top_vol["Natural"])}
    for k, v in nat_children_val.items():
        source_val[k] = make_year_dict(v)
    for k, v in nat_children_vol.items():
        source_vol[k] = make_year_dict(v)
    source_val["Synthetic"] = make_year_dict(source_top_val["Synthetic"])
    source_vol["Synthetic"] = make_year_dict(source_top_vol["Synthetic"])
    for k, v in syn_children_val.items():
        source_val[k] = make_year_dict(v)
    for k, v in syn_children_vol.items():
        source_vol[k] = make_year_dict(v)

    data_value["By Source"] = source_val
    data_volume["By Source"] = source_vol

    # ===== BY APPLICATION (hierarchical) =====
    app_top_shares = {
        "Fuel & Fuel Additives": 42,
        "Industrial Solvents": 18,
        "Alcoholic Beverages (Spirits, Wine, Beer)": 15,
        "Pharmaceutical": 10,
        "Cosmetics and Personal Care": 8,
        "Others (Chemical Intermediates etc.)": 7
    }
    app_top_val = split_values(total_val, app_top_shares)
    app_top_vol = split_values(total_vol, app_top_shares)

    fuel_child_shares = {
        "Gasoline Blending (e.g., E10, E15, E85)": 65,
        "Ethanol as Primary Fuel (Flex-fuel vehicles)": 35
    }
    solvent_child_shares = {
        "Paints and Coatings": 58,
        "Cleaning Agents": 42
    }
    pharma_child_shares = {
        "Disinfectants and Antiseptics": 55,
        "Drug Solvents": 45
    }
    cosmetics_child_shares = {
        "Fragrances": 35,
        "Hair Sprays": 30,
        "Lotions and Creams": 35
    }

    fuel_ch_val = split_children(app_top_val["Fuel & Fuel Additives"], fuel_child_shares)
    fuel_ch_vol = split_children(app_top_vol["Fuel & Fuel Additives"], fuel_child_shares)
    solvent_ch_val = split_children(app_top_val["Industrial Solvents"], solvent_child_shares)
    solvent_ch_vol = split_children(app_top_vol["Industrial Solvents"], solvent_child_shares)
    pharma_ch_val = split_children(app_top_val["Pharmaceutical"], pharma_child_shares)
    pharma_ch_vol = split_children(app_top_vol["Pharmaceutical"], pharma_child_shares)
    cosm_ch_val = split_children(app_top_val["Cosmetics and Personal Care"], cosmetics_child_shares)
    cosm_ch_vol = split_children(app_top_vol["Cosmetics and Personal Care"], cosmetics_child_shares)

    app_val = {}
    app_vol = {}

    # Fuel & Fuel Additives + children
    app_val["Fuel & Fuel Additives"] = make_year_dict(app_top_val["Fuel & Fuel Additives"])
    app_vol["Fuel & Fuel Additives"] = make_year_dict(app_top_vol["Fuel & Fuel Additives"])
    for k, v in fuel_ch_val.items():
        app_val[k] = make_year_dict(v)
    for k, v in fuel_ch_vol.items():
        app_vol[k] = make_year_dict(v)

    # Industrial Solvents + children
    app_val["Industrial Solvents"] = make_year_dict(app_top_val["Industrial Solvents"])
    app_vol["Industrial Solvents"] = make_year_dict(app_top_vol["Industrial Solvents"])
    for k, v in solvent_ch_val.items():
        app_val[k] = make_year_dict(v)
    for k, v in solvent_ch_vol.items():
        app_vol[k] = make_year_dict(v)

    # Alcoholic Beverages (no children)
    app_val["Alcoholic Beverages (Spirits, Wine, Beer)"] = make_year_dict(app_top_val["Alcoholic Beverages (Spirits, Wine, Beer)"])
    app_vol["Alcoholic Beverages (Spirits, Wine, Beer)"] = make_year_dict(app_top_vol["Alcoholic Beverages (Spirits, Wine, Beer)"])

    # Pharmaceutical + children
    app_val["Pharmaceutical"] = make_year_dict(app_top_val["Pharmaceutical"])
    app_vol["Pharmaceutical"] = make_year_dict(app_top_vol["Pharmaceutical"])
    for k, v in pharma_ch_val.items():
        app_val[k] = make_year_dict(v)
    for k, v in pharma_ch_vol.items():
        app_vol[k] = make_year_dict(v)

    # Cosmetics and Personal Care + children
    app_val["Cosmetics and Personal Care"] = make_year_dict(app_top_val["Cosmetics and Personal Care"])
    app_vol["Cosmetics and Personal Care"] = make_year_dict(app_top_vol["Cosmetics and Personal Care"])
    for k, v in cosm_ch_val.items():
        app_val[k] = make_year_dict(v)
    for k, v in cosm_ch_vol.items():
        app_vol[k] = make_year_dict(v)

    # Others (no children)
    app_val["Others (Chemical Intermediates etc.)"] = make_year_dict(app_top_val["Others (Chemical Intermediates etc.)"])
    app_vol["Others (Chemical Intermediates etc.)"] = make_year_dict(app_top_vol["Others (Chemical Intermediates etc.)"])

    data_value["By Application"] = app_val
    data_volume["By Application"] = app_vol

    # ===== BY PURITY GRADE (flat) =====
    purity_shares = {
        "Fuel-Grade Ethanol": 45,
        "Industrial-Grade Ethanol": 28,
        "Pharmaceutical-Grade Ethanol": 15,
        "Food-Grade Ethanol": 12
    }
    purity_val = split_values(total_val, purity_shares)
    purity_vol = split_values(total_vol, purity_shares)
    data_value["By Purity Grade"] = {k: make_year_dict(v) for k, v in purity_val.items()}
    data_volume["By Purity Grade"] = {k: make_year_dict(v) for k, v in purity_vol.items()}

    # ===== BY DISTRIBUTION CHANNEL (flat) =====
    dist_shares = {
        "Direct Sales": 58,
        "Distributors & Traders": 42
    }
    dist_val = split_values(total_val, dist_shares)
    dist_vol = split_values(total_vol, dist_shares)
    data_value["By Distribution Channel"] = {k: make_year_dict(v) for k, v in dist_val.items()}
    data_volume["By Distribution Channel"] = {k: make_year_dict(v) for k, v in dist_vol.items()}

    return data_value, data_volume

# Regional shares for India
region_shares = {
    "North India": 30,
    "South India": 28,
    "West India": 25,
    "East India": 17
}

# Generate India total
india_val_segments, india_vol_segments = generate_segment_data(total_value_base, total_volume_base)

# Add By Region to India
region_val_splits = split_values(total_value_base, region_shares)
region_vol_splits = split_values(total_volume_base, region_shares)
india_val_segments["By Region"] = {k: make_year_dict(v) for k, v in region_val_splits.items()}
india_vol_segments["By Region"] = {k: make_year_dict(v) for k, v in region_vol_splits.items()}

# Build full value.json and volume.json
value_json = {"India": india_val_segments}
volume_json = {"India": india_vol_segments}

# Generate data for each region
for region_name, share in region_shares.items():
    region_total_val = region_val_splits[region_name]
    region_total_vol = region_vol_splits[region_name]
    reg_val, reg_vol = generate_segment_data(region_total_val, region_total_vol)
    value_json[region_name] = reg_val
    volume_json[region_name] = reg_vol

# Build segmentation_analysis.json
seg_analysis = {
    "Global": {
        "By Type": {
            "Denatured Ethanol": {},
            "Completely Denatured Ethanol (CDE)": {},
            "Specially Denatured Ethanol (SDE)": {},
            "Undenatured Ethanol": {}
        },
        "By Source": {
            "Natural": {
                "Sugarcane": {},
                "Corn": {},
                "Wheat": {},
                "Barley": {},
                "Potatoes": {},
                "Cassava": {}
            },
            "Synthetic": {
                "Ethylene": {},
                "Petroleum-based feedstocks": {}
            }
        },
        "By Application": {
            "Fuel & Fuel Additives": {
                "Gasoline Blending (e.g., E10, E15, E85)": {},
                "Ethanol as Primary Fuel (Flex-fuel vehicles)": {}
            },
            "Industrial Solvents": {
                "Paints and Coatings": {},
                "Cleaning Agents": {}
            },
            "Alcoholic Beverages (Spirits, Wine, Beer)": {},
            "Pharmaceutical": {
                "Disinfectants and Antiseptics": {},
                "Drug Solvents": {}
            },
            "Cosmetics and Personal Care": {
                "Fragrances": {},
                "Hair Sprays": {},
                "Lotions and Creams": {}
            },
            "Others (Chemical Intermediates etc.)": {}
        },
        "By Purity Grade": {
            "Fuel-Grade Ethanol": {},
            "Industrial-Grade Ethanol": {},
            "Pharmaceutical-Grade Ethanol": {},
            "Food-Grade Ethanol": {}
        },
        "By Distribution Channel": {
            "Direct Sales": {},
            "Distributors & Traders": {}
        },
        "By Region": {
            "India": {
                "North India": {},
                "South India": {},
                "West India": {},
                "East India": {}
            }
        }
    }
}

# Write all files
with open("public/data/segmentation_analysis.json", "w") as f:
    json.dump(seg_analysis, f, indent=2)

with open("public/data/value.json", "w") as f:
    json.dump(value_json, f, indent=2)

with open("public/data/volume.json", "w") as f:
    json.dump(volume_json, f, indent=2)

print("All files generated successfully!")
print(f"Value entries for India: {len(value_json['India'])} segment types")
print(f"Volume entries for India: {len(volume_json['India'])} segment types")
print(f"Regions: {list(region_shares.keys())}")
print(f"Segment types: {[k for k in india_val_segments.keys() if k != 'By Region']}")
