import os
import sys

# Ensure backend directory is in the path
backend_dir = os.path.dirname(os.path.abspath(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Fix UnicodeEncodeError on Windows terminal
if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

from agent.tools import compute_birth_chart, geocode_place

SIGN_GLYPH_MAPPING = {
    "Aries": "♈", "Ari": "♈",
    "Taurus": "♉", "Tau": "♉",
    "Gemini": "♊", "Gem": "♊",
    "Cancer": "♋", "Can": "♋",
    "Leo": "♌",
    "Virgo": "♍", "Vir": "♍",
    "Libra": "♎", "Lib": "♎",
    "Scorpio": "♏", "Sco": "♏",
    "Sagittarius": "♐", "Sag": "♐",
    "Capricorn": "♑", "Cap": "♑",
    "Aquarius": "♒", "Aqu": "♒",
    "Pisces": "♓", "Pis": "♓"
}

def get_full_sign_name(abbr):
    mapping = {
        "Ari": "Aries", "Tau": "Taurus", "Gem": "Gemini", 
        "Can": "Cancer", "Leo": "Leo", "Vir": "Virgo", 
        "Lib": "Libra", "Sco": "Scorpio", "Sag": "Sagittarius", 
        "Cap": "Capricorn", "Aqu": "Aquarius", "Pis": "Pisces"
    }
    return mapping.get(abbr, abbr)

def print_mapping_table():
    print("--- SIGN -> GLYPH MAPPING TABLE ---")
    signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", 
             "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    mapping_str = " ".join([f"{sign}={SIGN_GLYPH_MAPPING[sign]}" for sign in signs])
    print(mapping_str)
    print("-" * 50)
    print()

def validate_chart(name, date_str, time_str, place_name, expected_traits):
    print(f"=== Chart Validation: {name} ===")
    print(f"Input: date={date_str}, time={time_str}, place={place_name}")
    
    # 1. Geocode
    geo_result = geocode_place.invoke({"place": place_name})
    if "error" in geo_result:
        print(f"Error geocoding {place_name}: {geo_result['error']}")
        return
    
    lat = geo_result["lat"]
    lon = geo_result["lon"]
    timezone = geo_result["timezone"]
    
    # 2. Compute chart
    chart_result = compute_birth_chart.invoke({
        "date_str": date_str,
        "lat": lat,
        "lon": lon,
        "timezone": timezone,
        "time_str": time_str
    })
    
    if "error" in chart_result:
        print(f"Error computing chart: {chart_result['error']}")
        return

    planets = chart_result.get("planets", {})
    houses = chart_result.get("houses", {})
    ascendant = chart_result.get("ascendant", {})
    
    print("\n-- Planets --")
    for p_name, p_data in planets.items():
        sign = p_data['sign']
        deg = p_data['position']
        glyph = SIGN_GLYPH_MAPPING.get(sign, "?")
        print(f"{p_name.capitalize()}: {sign} {deg}° {glyph}")
        if glyph == "?":
            print(f"  [!] FLAG: Unknown sign/glyph for {sign}")
            
    print("\n-- Ascendant --")
    if ascendant:
        sign = ascendant['sign']
        deg = ascendant['position']
        glyph = SIGN_GLYPH_MAPPING.get(sign, "?")
        print(f"Ascendant: {sign} {deg}° {glyph}")
        if glyph == "?":
            print(f"  [!] FLAG: Unknown sign/glyph for {sign}")
    else:
        print("Ascendant: Not available")
        
    print("\n-- Houses --")
    if houses:
        for i in range(1, 13):
            house_key = f"house_{i}"
            if house_key in houses:
                h_data = houses[house_key]
                sign = h_data['sign']
                deg = h_data['position']
                glyph = SIGN_GLYPH_MAPPING.get(sign, "?")
                print(f"House {i}: {sign} {deg}° {glyph}")
                if glyph == "?":
                    print(f"  [!] FLAG: Unknown sign/glyph for {sign}")
    else:
        print("Houses: Not available")

    print("\n-- Expected Validation --")
    for key, expected_val in expected_traits.items():
        if key == 'Ascendant':
            actual_sign = ascendant.get('sign', '') if ascendant else ''
        else:
            actual_sign = planets.get(key.lower(), {}).get('sign', '')
            
        full_actual = get_full_sign_name(actual_sign)
        expected_clean = expected_val.replace("(approx)", "").strip()
        
        if full_actual == expected_clean:
            print(f"✅ {key}: {full_actual} matches expected {expected_val}")
        else:
            print(f"❌ {key}: {full_actual} (Actual) DOES NOT MATCH expected {expected_val}")
    
    print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    print_mapping_table()
    
    # Chart 1: Kurt Cobain
    validate_chart(
        name="Kurt Cobain",
        date_str="1967-02-20",
        time_str="19:20",
        place_name="Aberdeen, Washington USA",
        expected_traits={
            "Sun": "Pisces",
            "Moon": "Cancer",
            "Ascendant": "Virgo",
            "Mercury": "Pisces",
            "Venus": "Pisces"
        }
    )
    
    # Chart 2: Elon Musk
    validate_chart(
        name="Elon Musk",
        date_str="1971-06-28",
        time_str="07:30",
        place_name="Pretoria, South Africa",
        expected_traits={
            "Sun": "Cancer",
            "Mars": "Aquarius"
        }
    )
    
    # Chart 3: Taylor Swift
    validate_chart(
        name="Taylor Swift",
        date_str="1989-12-13",
        time_str="17:17",
        place_name="West Reading, Pennsylvania USA",
        expected_traits={
            "Sun": "Sagittarius",
            "Moon": "Cancer",
            "Ascendant": "Cancer",
            "Venus": "Aquarius"
        }
    )
