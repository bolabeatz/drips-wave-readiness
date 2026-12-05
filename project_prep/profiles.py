PROFILES = {
    "generic": ["hygiene","docs","code","test_quality","ci","metadata","security","supply_chain","runtime","freshness","licenses"],
    "stellar-soroban": ["hygiene","docs","code","test_quality","ci","metadata","security","supply_chain","stellar","deployment","runtime","freshness","licenses","governance"],
    "nextjs-workers": ["hygiene","docs","code","test_quality","ci","metadata","security","supply_chain","runtime","freshness","licenses","governance"],
    "node-api": ["hygiene","docs","code","test_quality","ci","metadata","security","supply_chain","runtime","freshness","licenses"],
    "cli": ["hygiene","docs","code","test_quality","ci","metadata","security","supply_chain","freshness","licenses"],
}
def categories_for(profile):
    return PROFILES.get(profile, PROFILES["generic"])
