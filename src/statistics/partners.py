"""Partners / participants per activity, for the PARTICIPANTS/PARTIENERS column.

Sources:
- input/documents/Book.pdf (PARTICIPANTS/PARTIENERS column) — authoritative where filled.
- Inferred from the activity text (organiser, programme, institution named).

Key format: "<period>|<normalised activity>" where normalised = lowercase,
alphanumerics only, single spaces (same rule as compute_stats.norm_activity).
"""

import re


def norm_activity(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


# period|norm_activity -> partners display string
PARTNERS = {
    # ---------------- Février ----------------
    "2026-02|launch of banana bunchy top disease stdf project": "STDF",
    "2026-02|app side session dry run": "APP",
    "2026-02|presentation of the outcome of the study by apd toward coherent delivery enhancing the coordination mechanism for caadp kampala implementation 2026 2035": "APD, CAADP",
    "2026-02|wp9 meeting afropeace": "Afropeace",
    # ---------------- Mars ----------------
    "2026-03|reunion avec les onpvs sur le theme finalisation de la pre cpm 20 app": "ONPV",
    "2026-03|virtual presentation on the caadp biennial review cycle and process": "CAADP",
    "2026-03|afcfta secretariat fifth 5th meeting of the sub committee on sanitary and phytosanitary measures sps": "AfCFTA",
    "2026-03|high level dialogue and workshop on dissemination and implementation planning for the caadp kampala implementation guidelines and domestication tools": "CAADP",
    "2026-03|continental technical workshop on the caadp kampala results framework and biennial review indicators": "CAADP",
    "2026-03|international organizing committee ippc regional workshops africa meeting 2 2nd coordination meeting of the ippc regional workshop for africa to be held from 4 to 7 august 2026 libreville gabon": "IPPC",
    "2026-03|courtesy visit of mr david beer ceo trademark africa at au iapsc": "TradeMark Africa",
    "2026-03|continental biopesticides guidelines workshop preparation 13 15 april 2026 in nairobi cabi iapsc": "CABI",
    "2026-03|form a template heu alice filled p brat docx karl h thunes iapsc the filled form a template for cirad for future projects s partner": "CIRAD",
    "2026-03|follow up collaboration between cfia and au iapsc": "CFIA",
    "2026-03|assembl e g n rale croplife cameroun": "CropLife Cameroun",
    "2026-03|biopesticide guideline writeshop": "CABI",
    "2026-03|assembl e g n rale croplife": "CropLife",
    # ---------------- Avril ----------------
    "2026-04|3rd biopesticides writeshop preparation meeting cabi iapsc": "CABI",
    "2026-04|cabi iapsc pre meeting with participants in preparation for the continental biopesticides guidelines workshop 13 15 april 2026": "CABI",
    "2026-04|collaborating on au germany agricultural policy dialogue apd in cameroon": "APD (AU–Allemagne)",
    "2026-04|follow up collaboration between cfia and au iapsc": "CFIA",
    "2026-04|assembl e g n rale croplife cameroun": "CropLife Cameroun",
    "2026-04|continental biopesticides guidelines write shop": "CABI",
    "2026-04|fao high level webinar plant health linking experience innovation technology and policy": "FAO",
    "2026-04|2027 programme budget consultations with development partners": "Partenaires de développement",
    "2026-04|invitation minader": "MINADER",
    "2026-04|app tot workshop ethiopia preparatory meeting": "APP",
    # ---------------- Mai ----------------
    "2026-05|5th international day of plant health 2026 on the theme plant biosecurity for food security jointly organised with minader": "MINADER, IPPC",
    "2026-05|technical speakers and panelists in the session on plant biosecurity for food security": "IPPC",
    "2026-05|strategic invitation to au technical institutions to contribute to atdf 2026 flagship publication trademark africa tma high level technical consultations": "TradeMark Africa, ATDF",
    "2026-05|celebration of the international day of plant health idph": "IPPC",
    # ---------------- Juin ----------------
    "2026-06|invitation aphews contract discussion": "APHEWS",
    "2026-06|atelier r gional de domestication de la d claration de kamapala par les etats membres de la ceeac et de validation de la strat gie r gional de d veloppement de la riziculture en afrique centrale": "CEEAC",
    "2026-06|stdf working group meeting": "STDF",
    "2026-06|app tot preparatory meeting": "APP",
    # ---------------- Juillet ----------------
    "2026-07|stdf working group meeting": "STDF",
    "2026-07|app tot preparatory meeting": "APP",
    "2026-07|strategic partnership forum for the africa phytosanitary programme app": "APP",
    "2026-07|the africa phytosanitary programme app phase 3 train the trainer workshop": "APP",
    "2026-07|project planning and first national training of trainers tot workshop on banana bunchy top disease bbtd": "FAO",
    "2026-07|the african seed and biotechnology partnership platform technical working group meeting": "African Seed and Biotechnology Partnership Platform",
    "2026-07|plant health regional convening organized by wave": "WAVE",
    "2026-07|launch of the african union framework for amr control 2 0 and africa cdc food safety strategic framework": "Africa CDC, Union Africaine",
    "2026-07|preparatory meeting with ssb committee and nppos for regional workshop libreville": "NPPOs",
    # ---------------- Août ----------------
    "2026-08|preparatory meetings with the eccas commission of agriculture ippc and the fao central african subregion ahead of the ippc regional workshop": "ECCAS, IPPC, FAO",
    "2026-08|2026 international plant protection convention ippc regional workshop for africa": "IPPC",
    "2026-08|capacity building workshop organized by barry callebaut": "Barry Callebaut Society",
    "2026-08|upscaling the benefits of push pull technology for sustainable agricultural intensification in east africa final review meeting": "icipe (Push-Pull Partnership)",
    "2026-08|continental meeting to co create the implementation roadmap and continental accountability mechanisms for the au framework for amr control 2026 2030": "Union Africaine",
    "2026-08|arbe departmental meeting draft agenda welcome remarks progress report on the implementation of the annual workplans and q3 mission matrix presentation of the budget execution report and proposed acceleration plans urgent matters and major planned activities for 2026 aob closure": "ARBE",
    "2026-08|courtesy call to au iapsc offices by delegation from the pan african parliament pap comprising hon suleyman saho minister of agriculture the gambia and chair of the pap committee on agriculture and mr galal ari clerk of the pap agriculture committee": "Pan African Parliament (PAP)",
    "2026-08|invitation to join the technical team for the 2026 caadp partnership platform": "CAADP",
    "2026-08|caadp pp technical team meeting": "CAADP",
    # ---------------- Septembre ----------------
    "2026-09|the auc arbe 22nd annual comprehensive africa agriculture development programme partnership platform caadp pp meeting": "ARBE, CAADP",
    "2026-09|the 20th caribbean week of agriculture cwa 20": "CARICOM",
    # ---------------- Octobre ----------------
    "2026-10|the 20th caribbean week of agriculture cwa 20": "CARICOM",
    "2026-10|the inaugural african union seed summit in mbabane kingdom of eswatini": "Union Africaine",
    "2026-10|tc rppo in riyad saudi arabia": "RPPO",
    "2026-10|workshop to relaunch the project harmonization of the phytosanitary legislative framework of central africa": "ECCAS",
    "2026-10|follow up on the eu omnibus discussion": "CLAME",
    "2026-10|26th biennial scientific conference of the african association of insect scientists": "African Association of Insect Scientists",
    # ---------------- Novembre ----------------
    "2026-11|seed traders association of kenya stak 2026 congress": "STAK",
    "2026-11|arbe staff hybrid meeting": "ARBE",
    "2026-11|initiative open ephyto aace": "AACE",
    "2026-11|meeting of the working group of the stdf meeting for all stdf developing country experts": "STDF",
    "2026-11|cote d ivoire caadp pre planning meeting 1 on caadp kampala capacity building coordination and implementation plan support": "CAADP",
    "2026-11|the 7th steering group meeting and 3rd general assembly of the african seed and biotechnology partnership platform": "African Seed and Biotechnology Partnership Platform",
    "2026-11|atelier de renforcement des capacit s des personnels de terrain de la r gion de l ouest cameroun organis par croplife cameroun": "CropLife Cameroun, MINADER, MINCOMMERCE, Douanes, FMO",
    "2026-11|african union meeting to finalize the caadp kampala results framework and develop the capacity building and implementation support strategy": "CAADP",
    "2026-11|africa trade and development forum atdf 2026 themed building africa s exports through quality at the ethiopian skylight hotel": "TradeMark Africa",
    "2026-11|leveraging eu african public private partnerships to scale innovative crop protection solutions and reduce reliance on synthetic pesticides in tropical agricultural value chains organised by colead cirad": "COLEAD & CIRAD",
    "2026-11|8 me session ordinaire d homologation des pesticides en afrique centrale": "CEEAC",
    "2026-11|49th annual meeting of north american plant protection organization nappo": "NAPPO",
    "2026-11|atelier r gional de renforcement des capacit s des agents de surveillance sur les techniques de collecte de donn es dans le programme phytosanitaire africain": "APP",
    # ---------------- Décembre (depuis Book.pdf) ----------------
    "2026-12|atelier r gional de renforcement des capacit s des agents de surveillance sur les techniques de collecte de donn es dans le programme phytosanitaire africain": "APP",
    "2026-12|nppos engagement meeting strengthening african coordination and representation in ippc governance and technical bodies": "NPPOs",
    "2026-12|stdf pg 1016 mel onboarding": "STDF, IITA",
    "2026-12|african group meeting": "African Group of Ambassadors",
    "2026-12|workshop on pastoralism in africa": "ARBE",
}


def partners_for(period: str, activity: str) -> str:
    return PARTNERS.get(f"{period}|{norm_activity(activity)}", "")
