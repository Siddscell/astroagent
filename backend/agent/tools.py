"""
AstroAgent Tools — Four LangChain @tool functions for astrological computation.

Tools:
    1. geocode_place      — Resolve place name → lat/lon/timezone
    2. compute_birth_chart — Compute full natal chart using Kerykeion (Swiss Ephemeris)
    3. get_daily_transits  — Compute today's transiting aspects to a natal chart
    4. knowledge_lookup    — RAG query over astrology reference notes (FAISS)

All tools are decorated with @tool for LangChain/LangGraph integration.
"""

import logging
from datetime import datetime, date
from typing import Optional

from langchain_core.tools import tool

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Tool 1: Geocode Place
# ---------------------------------------------------------------------------

@tool
def geocode_place(place: str) -> dict:
    """Resolve a place name to geographic coordinates and timezone.

    Use this tool whenever a user provides a birth place or location that
    needs to be converted to latitude, longitude, and timezone for chart
    computation.

    Args:
        place: A place name string, e.g. "Mumbai, India" or "New York, USA"

    Returns:
        Dict with keys: lat, lon, timezone, display_name.
        On failure, returns dict with 'error' key.
    """
    from geopy.geocoders import Nominatim
    from timezonefinder import TimezoneFinder

    try:
        geolocator = Nominatim(user_agent="astroagent", timeout=10)
        location = geolocator.geocode(place)

        if location is None:
            return {
                "error": f"Could not find location: '{place}'. "
                         "Please try a more specific name like 'Mumbai, Maharashtra, India'."
            }

        tf = TimezoneFinder()
        tz_str = tf.timezone_at(lat=location.latitude, lng=location.longitude)

        if tz_str is None:
            tz_str = "UTC"
            logger.warning(f"Could not determine timezone for {place}, defaulting to UTC")

        return {
            "lat": round(location.latitude, 6),
            "lon": round(location.longitude, 6),
            "timezone": tz_str,
            "display_name": location.address,
        }

    except Exception as e:
        logger.error(f"Geocoding error for '{place}': {e}")
        return {"error": f"Geocoding failed for '{place}': {str(e)}"}


# ---------------------------------------------------------------------------
# Tool 2: Compute Birth Chart
# ---------------------------------------------------------------------------

@tool
def compute_birth_chart(
    date_str: str,
    lat: float,
    lon: float,
    timezone: str,
    time_str: Optional[str] = None,
) -> dict:
    """Compute a full natal birth chart given birth date, location, and optional time.

    Uses the Swiss Ephemeris (via Kerykeion) for accurate planetary positions.
    If birth time is unknown, noon (12:00) is used and a caveat is flagged.

    Args:
        date_str: Birth date in YYYY-MM-DD format.
        lat:      Latitude in decimal degrees (positive = North).
        lon:      Longitude in decimal degrees (positive = East).
        timezone: IANA timezone string, e.g. "Asia/Kolkata".
        time_str: Optional birth time in HH:MM 24-hour format. If omitted, noon is used.

    Returns:
        Dict containing planets (sign, degree, retrograde), houses, ascendant,
        and a time_unknown flag.
    """
    from kerykeion import AstrologicalSubjectFactory

    try:
        # Parse date
        birth_date = datetime.strptime(date_str, "%Y-%m-%d")
        year = birth_date.year
        month = birth_date.month
        day = birth_date.day

        # Parse time (default to noon if unknown)
        time_unknown = time_str is None or time_str.strip() == ""
        if time_unknown:
            hour, minute = 12, 0
        else:
            time_parts = time_str.strip().split(":")
            hour = int(time_parts[0])
            minute = int(time_parts[1]) if len(time_parts) > 1 else 0

        # Validate ranges
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            return {"error": f"Invalid time: {time_str}. Use HH:MM in 24-hour format."}

        # Compute chart using Kerykeion (Swiss Ephemeris under the hood)
        # houses_system_identifier='P' = Placidus (default)
        subject = AstrologicalSubjectFactory.from_birth_data(
            name="User",
            year=year,
            month=month,
            day=day,
            hour=hour,
            minute=minute,
            lat=lat,
            lng=lon,
            tz_str=timezone,
            online=False,  # Don't make network calls for geonames
        )

        # Extract planet positions
        planet_names = [
            "sun", "moon", "mercury", "venus", "mars",
            "jupiter", "saturn", "uranus", "neptune", "pluto",
        ]
        planets = {}
        for name in planet_names:
            obj = getattr(subject, name)
            planets[name] = {
                "sign": obj.sign,
                "position": round(obj.position, 2),
                "abs_position": round(obj.abs_pos, 2),
                "retrograde": obj.retrograde,
            }

        # Only compute houses and Ascendant when birth time is known
        if not time_unknown:
            house_attrs = [
                "first_house", "second_house", "third_house", "fourth_house",
                "fifth_house", "sixth_house", "seventh_house", "eighth_house",
                "ninth_house", "tenth_house", "eleventh_house", "twelfth_house",
            ]
            houses = {}
            for i, attr in enumerate(house_attrs, 1):
                obj = getattr(subject, attr)
                houses[f"house_{i}"] = {
                    "sign": obj.sign,
                    "position": round(obj.position, 2),
                }

            # Ascendant = 1st house cusp
            ascendant = {
                "sign": subject.first_house.sign,
                "position": round(subject.first_house.position, 2),
            }
        else:
            houses = None
            ascendant = None

        result = {
            "planets": planets,
            "time_known": not time_unknown,
            "ascendant_available": not time_unknown,
            "houses_available": not time_unknown,
            "house_system": "Placidus",
            "zodiac_type": "Tropical",
            "birth_date": date_str,
            "birth_time": time_str if not time_unknown else "12:00 (noon, assumed)",
            "coordinates": {"lat": lat, "lon": lon},
            "timezone": timezone,
        }

        if houses is not None:
            result["houses"] = houses
        if ascendant is not None:
            result["ascendant"] = ascendant

        return result

    except ValueError as e:
        return {"error": f"Invalid date or time format: {str(e)}. Use YYYY-MM-DD for date and HH:MM for time."}
    except Exception as e:
        logger.error(f"Birth chart computation error: {e}", exc_info=True)
        return {"error": f"Failed to compute birth chart: {str(e)}"}


# ---------------------------------------------------------------------------
# Tool 3: Get Daily Transits
# ---------------------------------------------------------------------------

@tool
def get_daily_transits(
    transit_date: str,
    natal_chart: dict,
) -> dict:
    """Compute today's planetary transits and their aspects to a natal chart.

    Calculates current planetary positions and checks for major aspects
    (conjunction, opposition, trine, square, sextile) against natal planet
    positions.

    Args:
        transit_date: The date to compute transits for, in YYYY-MM-DD format.
        natal_chart:  The natal chart dict as returned by compute_birth_chart.

    Returns:
        Dict with 'transit_planets' (current positions) and 'active_aspects'
        (list of aspects between transiting and natal planets).
    """
    from kerykeion import AstrologicalSubjectFactory
    from kerykeion.aspects import AspectsFactory

    try:
        # Parse transit date
        t_date = datetime.strptime(transit_date, "%Y-%m-%d")

        # Get natal chart coordinates and timezone
        coords = natal_chart.get("coordinates", {})
        lat = coords.get("lat", 0.0)
        lon = coords.get("lon", 0.0)
        tz = natal_chart.get("timezone", "UTC")

        # Reconstruct natal subject for aspect computation
        birth_date_str = natal_chart.get("birth_date", "2000-01-01")
        birth_date = datetime.strptime(birth_date_str, "%Y-%m-%d")

        birth_time_str = natal_chart.get("birth_time", "12:00")
        # Handle the "(noon, assumed)" suffix
        clean_time = birth_time_str.split("(")[0].strip()
        if ":" in clean_time:
            bh, bm = int(clean_time.split(":")[0]), int(clean_time.split(":")[1])
        else:
            bh, bm = 12, 0

        natal_subject = AstrologicalSubjectFactory.from_birth_data(
            name="Natal",
            year=birth_date.year,
            month=birth_date.month,
            day=birth_date.day,
            hour=bh,
            minute=bm,
            lat=lat,
            lng=lon,
            tz_str=tz,
            online=False,
        )

        # Create transit subject (current planetary positions)
        transit_subject = AstrologicalSubjectFactory.from_birth_data(
            name="Transit",
            year=t_date.year,
            month=t_date.month,
            day=t_date.day,
            hour=12,
            minute=0,
            lat=lat,
            lng=lon,
            tz_str=tz,
            online=False,
        )

        # Get transit planet positions
        planet_names = [
            "sun", "moon", "mercury", "venus", "mars",
            "jupiter", "saturn", "uranus", "neptune", "pluto",
        ]
        transit_planets = {}
        for name in planet_names:
            obj = getattr(transit_subject, name)
            transit_planets[name] = {
                "sign": obj.sign,
                "position": round(obj.position, 2),
                "abs_position": round(obj.abs_pos, 2),
                "retrograde": obj.retrograde,
            }

        # Compute transit-to-natal aspects using Kerykeion's dual chart factory
        dual_aspects = AspectsFactory.dual_chart_aspects(transit_subject, natal_subject)

        # Filter to major aspects with reasonable orbs
        MAJOR_ASPECTS = {"conjunction", "opposition", "trine", "square", "sextile"}
        MAX_ORB = 8.0

        active_aspects = []
        for aspect in dual_aspects.aspects:
            aspect_type = aspect.aspect.lower() if hasattr(aspect, 'aspect') else str(aspect.aspect).lower()
            if aspect_type in MAJOR_ASPECTS and abs(aspect.orbit) <= MAX_ORB:
                active_aspects.append({
                    "transit_planet": aspect.p1_name,
                    "aspect": aspect.aspect,
                    "natal_planet": aspect.p2_name,
                    "orb": round(abs(aspect.orbit), 2),
                    "description": _describe_transit_aspect(
                        aspect.p1_name, aspect.aspect, aspect.p2_name
                    ),
                })

        return {
            "date": transit_date,
            "transit_planets": transit_planets,
            "active_aspects": active_aspects,
            "total_aspects_found": len(active_aspects),
        }

    except Exception as e:
        logger.error(f"Transit computation error: {e}", exc_info=True)
        return {"error": f"Failed to compute transits: {str(e)}"}


def _describe_transit_aspect(transit_planet: str, aspect: str, natal_planet: str) -> str:
    """Generate a brief human-readable description of a transit aspect."""
    aspect_meanings = {
        "conjunction": "merges energy with",
        "opposition": "creates tension with",
        "trine": "harmonizes with",
        "square": "challenges",
        "sextile": "supports",
    }
    verb = aspect_meanings.get(aspect.lower(), "aspects")
    return f"Transiting {transit_planet} {verb} your natal {natal_planet}"


# ---------------------------------------------------------------------------
# Tool 4: Knowledge Lookup (RAG)
# ---------------------------------------------------------------------------

@tool
def knowledge_lookup(query: str) -> dict:
    """Look up astrology reference knowledge to ground interpretations.

    Searches a curated knowledge base of astrology reference material using
    semantic similarity. Use this to find information about planet meanings,
    house interpretations, aspect descriptions, and astrological concepts.

    Args:
        query: A natural language query about astrology, e.g.
               "what does Saturn in the 7th house mean?"

    Returns:
        Dict with 'results' (list of top-3 matching text chunks with source)
        or 'error' on failure.
    """
    try:
        import sys
        import os
        # Add backend to path for imports
        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if backend_dir not in sys.path:
            sys.path.insert(0, backend_dir)

        from rag.vectorstore import query_knowledge_base

        results = query_knowledge_base(query, k=3)
        return {
            "query": query,
            "results": results,
            "num_results": len(results),
        }

    except ImportError:
        logger.warning("RAG vectorstore not built yet. Returning empty results.")
        return {
            "query": query,
            "results": [],
            "num_results": 0,
            "note": "Knowledge base not yet initialized. Run vectorstore.py to build the index.",
        }
    except Exception as e:
        logger.error(f"Knowledge lookup error: {e}", exc_info=True)
        return {"error": f"Knowledge lookup failed: {str(e)}"}
