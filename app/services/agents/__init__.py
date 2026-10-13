"""
Multi-Agent Universal Architecture Package
"""
from app.services.agents.geolegal_agent import run_geolegal_agent
from app.services.agents.academic_agent import run_academic_agent
from app.services.agents.profile_agent import run_profile_agent
from app.services.agents.synthesizer_agent import run_synthesizer_agent
from app.services.agents.sentinel_agent import (
    run_sentinel_scan,
    get_active_legal_intelligence,
    seed_default_regulations_if_empty
)
