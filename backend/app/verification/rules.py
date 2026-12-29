def decide(nvd, kev):
    """nvd, kev: parsed records or None. Pure rules, no DB, no LLM."""
    if nvd and nvd.get("vulnStatus") == "Rejected":
        exists = ("DISPUTED", "NVD marks this CVE as Rejected")
    elif nvd:
        exists = ("VERIFIED", "NVD record found")
    elif kev:
        exists = ("VERIFIED", "Listed in CISA KEV")
    else:
        exists = ("UNVERIFIED", "No record found; this does not prove it is false")

    if kev:
        exploited = ("VERIFIED", "Listed in CISA KEV")
    else:
        exploited = ("UNVERIFIED", "Not in our KEV data; exploitation is not ruled out")
    return {"exists": exists, "exploited": exploited}
