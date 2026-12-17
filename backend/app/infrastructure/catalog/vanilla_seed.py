from app.domain.catalog.models import (
    CultureDefinition,
    GeneCategory,
    GeneDefinition,
    ModProfile,
    ReligionDefinition,
    TraitCategory,
    TraitDefinition,
)


def build_vanilla_traits() -> tuple[TraitDefinition, ...]:
    return (
        *_build_personality_traits(),
        *_build_education_traits(),
        *_build_secondary_traits(),
    )


def _build_personality_traits() -> tuple[TraitDefinition, ...]:
    personality_rows: tuple[tuple[str, str, tuple[str, ...]], ...] = (
        ("brave", "Brave", ("craven",)),
        ("craven", "Craven", ("brave",)),
        ("ambitious", "Ambitious", ("content",)),
        ("content", "Content", ("ambitious",)),
        ("diligent", "Diligent", ("lazy",)),
        ("lazy", "Lazy", ("diligent",)),
        ("temperate", "Temperate", ("gluttonous",)),
        ("gluttonous", "Gluttonous", ("temperate",)),
        ("chaste", "Chaste", ("lustful",)),
        ("lustful", "Lustful", ("chaste",)),
        ("generous", "Generous", ("greedy",)),
        ("greedy", "Greedy", ("generous",)),
        ("patient", "Patient", ("impatient",)),
        ("impatient", "Impatient", ("patient",)),
        ("humble", "Humble", ("arrogant",)),
        ("arrogant", "Arrogant", ("humble",)),
        ("honest", "Honest", ("deceitful",)),
        ("deceitful", "Deceitful", ("honest",)),
        ("calm", "Calm", ("wrathful",)),
        ("wrathful", "Wrathful", ("calm",)),
        ("just", "Just", ("arbitrary",)),
        ("arbitrary", "Arbitrary", ("just",)),
        ("compassionate", "Compassionate", ("callous", "sadistic")),
        ("callous", "Callous", ("compassionate", "sadistic")),
        ("sadistic", "Sadistic", ("compassionate", "callous")),
        ("gregarious", "Gregarious", ("shy",)),
        ("shy", "Shy", ("gregarious",)),
        ("zealous", "Zealous", ("cynical",)),
        ("cynical", "Cynical", ("zealous",)),
        ("trusting", "Trusting", ("paranoid",)),
        ("paranoid", "Paranoid", ("trusting",)),
        ("forgiving", "Forgiving", ("vengeful",)),
        ("vengeful", "Vengeful", ("forgiving",)),
        ("stubborn", "Stubborn", ("fickle",)),
        ("fickle", "Fickle", ("stubborn",)),
    )
    return tuple(
        TraitDefinition(
            identifier=identifier,
            category=TraitCategory.PERSONALITY,
            display_name=label,
            opposites=opposites,
        )
        for identifier, label, opposites in personality_rows
    )


def _build_education_traits() -> tuple[TraitDefinition, ...]:
    attributes = ("diplomacy", "martial", "stewardship", "intrigue", "learning")
    tiers = (1, 2, 3, 4, 5)
    return tuple(
        TraitDefinition(
            identifier=f"education_{attribute}_{tier}",
            category=TraitCategory.EDUCATION,
            display_name=f"{attribute.capitalize()} Education (Tier {tier})",
        )
        for attribute in attributes
        for tier in tiers
    )


def _build_secondary_traits() -> tuple[TraitDefinition, ...]:
    secondary_rows: tuple[tuple[str, TraitCategory, str], ...] = (
        ("strategist", TraitCategory.LIFESTYLE, "Strategist"),
        ("gallant", TraitCategory.LIFESTYLE, "Gallant"),
        ("overseer", TraitCategory.LIFESTYLE, "Overseer"),
        ("administrator", TraitCategory.LIFESTYLE, "Administrator"),
        ("architect", TraitCategory.LIFESTYLE, "Architect"),
        ("avaricious", TraitCategory.LIFESTYLE, "Avaricious"),
        ("scholar", TraitCategory.LIFESTYLE, "Scholar"),
        ("theologian", TraitCategory.LIFESTYLE, "Theologian"),
        ("schemer", TraitCategory.LIFESTYLE, "Schemer"),
        ("diplomat", TraitCategory.LIFESTYLE, "Diplomat"),
        ("august", TraitCategory.LIFESTYLE, "August"),
        ("poet", TraitCategory.LIFESTYLE, "Poet"),
        ("holy_warrior", TraitCategory.COMMANDER, "Holy Warrior"),
        ("logistician", TraitCategory.COMMANDER, "Logistician"),
        ("military_engineer", TraitCategory.COMMANDER, "Military Engineer"),
        ("aggressive_attacker", TraitCategory.COMMANDER, "Aggressive Attacker"),
        ("unyielding_defender", TraitCategory.COMMANDER, "Unyielding Defender"),
        ("organizer", TraitCategory.COMMANDER, "Organizer"),
        ("crusader_king", TraitCategory.FAME, "Crusader King"),
        ("faith_warrior", TraitCategory.FAME, "Crusader / Mujahid"),
        ("pilgrim", TraitCategory.FAME, "Pilgrim"),
        ("intellect_good_1", TraitCategory.PHYSICAL, "Quick"),
        ("intellect_good_2", TraitCategory.PHYSICAL, "Intelligent"),
        ("intellect_good_3", TraitCategory.PHYSICAL, "Genius"),
        ("physique_good_1", TraitCategory.PHYSICAL, "Hale"),
        ("physique_good_2", TraitCategory.PHYSICAL, "Robust"),
        ("physique_good_3", TraitCategory.PHYSICAL, "Herculean"),
        ("beauty_good_1", TraitCategory.PHYSICAL, "Comely"),
        ("beauty_good_2", TraitCategory.PHYSICAL, "Pretty"),
        ("giant", TraitCategory.PHYSICAL, "Giant"),
        ("scarred", TraitCategory.PHYSICAL, "Scarred"),
    )
    return tuple(
        TraitDefinition(identifier=identifier, category=category, display_name=label)
        for identifier, category, label in secondary_rows
    )


def build_vanilla_cultures() -> tuple[CultureDefinition, ...]:
    rows: tuple[tuple[str, str, str, tuple[str, ...]], ...] = (
        ("catalan", "iberian", "Catalan", ("català", "catalana", "catalunya", "valencià", "valenciana", "corona d'aragó", "barcelona")),
        ("aragonese", "iberian", "Aragonese", ("aragonès", "aragonesa", "aragón", "arago")),
        ("castilian", "iberian", "Castilian", ("castellà", "castellana", "castilla", "castella")),
        ("galician", "iberian", "Galician", ("gallec", "gallega", "galicia")),
        ("asturleonese", "iberian", "Asturleonese", ("lleonès", "leonese", "asturian")),
        ("basque", "iberian", "Basque", ("basc", "basca", "vasco", "navarra", "euskaldun")),
        ("portuguese", "iberian", "Portuguese", ("portuguès", "portuguesa", "portugal")),
        ("andalusian", "iberian", "Andalusian", ("andalusí", "al-andalus", "andalusi")),
        ("occitan", "frankish", "Occitan", ("occità", "occitana", "provençal", "montpeller", "montpellier", "languedoc")),
        ("french", "frankish", "French", ("francès", "francesa", "france", "frança", "frankish")),
        ("norman", "frankish", "Norman", ("normand", "normanda", "normandy")),
        ("english", "west_germanic", "English", ("anglès", "anglesa", "england")),
        ("anglo_saxon", "west_germanic", "Anglo-Saxon", ("anglosaxó", "anglo-saxon")),
        ("scottish", "goidelic", "Scottish", ("escocès", "escocesa", "scotland")),
        ("irish", "goidelic", "Irish", ("irlandès", "irlandesa", "ireland")),
        ("welsh", "brythonic", "Welsh", ("gal·lès", "wales")),
        ("breton", "brythonic", "Breton", ("bretó", "bretona", "brittany")),
        ("italian", "latin", "Italian", ("italià", "italiana", "toscana", "florence")),
        ("cisalpine", "latin", "Cisalpine", ("llombard", "lombard", "milà", "venetian")),
        ("sicilian", "latin", "Sicilian", ("sicilià", "siciliana", "sicília", "naples")),
        ("sardinian", "latin", "Sardinian", ("sard", "sarda", "sardenya")),
        ("roman", "latin", "Roman", ("romà", "romana", "latina")),
        ("greek", "byzantine", "Greek", ("grec", "grega", "bizantí", "byzantine", "constantinople")),
        ("swabian", "central_germanic", "Swabian", ("suabi", "swabia", "hohenstaufen")),
        ("franconian", "central_germanic", "Franconian", ("francònia", "alemany", "german")),
        ("bavarian", "central_germanic", "Bavarian", ("bavarès", "bavaria", "austrian")),
        ("saxon", "central_germanic", "Saxon", ("saxó", "saxònia")),
        ("dutch", "central_germanic", "Dutch", ("flamenc", "neerlandès", "flanders")),
        ("norse", "north_germanic", "Norse", ("nòrdic", "viking", "scandinavian")),
        ("danish", "north_germanic", "Danish", ("danès", "denmark")),
        ("swedish", "north_germanic", "Swedish", ("suec", "sweden")),
        ("norwegian", "north_germanic", "Norwegian", ("noruec", "norway")),
        ("polish", "west_slavic", "Polish", ("polonès", "poland")),
        ("czech", "west_slavic", "Czech", ("txec", "bohemian", "bohèmia")),
        ("hungarian", "magyar", "Hungarian", ("hongarès", "hungary", "magyar")),
        ("russian", "east_slavic", "Russian", ("rus", "russa", "kievan rus")),
        ("bedouin", "arabic", "Bedouin", ("àrab", "arab", "arabia")),
        ("maghrebi", "berber", "Maghrebi", ("magribí", "berber", "amazigh", "moroccan")),
        ("egyptian", "arabic", "Egyptian", ("egipci", "egypt")),
        ("levantine", "arabic", "Levantine", ("llevantí", "syrian", "damascus")),
        ("persian", "iranian", "Persian", ("persa", "iranian", "persia")),
        ("turkish", "turkic", "Turkish", ("turc", "seljuk", "ottoman", "oguz")),
        ("armenian", "byzantine", "Armenian", ("armeni", "armenia")),
        ("georgian", "caucasian", "Georgian", ("georgià", "georgia")),
        ("sephardi", "israelite", "Sephardi", ("sefardita", "sephardic")),
    )
    return tuple(
        CultureDefinition(
            identifier=identifier,
            heritage=heritage,
            display_name=display_name,
            aliases=aliases,
        )
        for identifier, heritage, display_name, aliases in rows
    )


def build_vanilla_religions() -> tuple[ReligionDefinition, ...]:
    rows: tuple[tuple[str, str, str, tuple[str, ...]], ...] = (
        ("catholic", "christianity_religion", "Catholic", ("catòlic", "catòlica", "catolicisme", "católico", "església catòlica", "roman catholic", "cristianisme llatí")),
        ("orthodox", "christianity_religion", "Orthodox", ("ortodox", "ortodoxa", "eastern orthodox", "església ortodoxa")),
        ("mozarabic", "christianity_religion", "Mozarabic", ("mossàrab", "mozárabe")),
        ("insular_celtic", "christianity_religion", "Insular Christianity", ("celta", "insular")),
        ("coptic", "christianity_religion", "Coptic", ("copte", "copta")),
        ("apostolic", "christianity_religion", "Apostolic", ("apostòlic", "armenian apostolic")),
        ("cathar", "christianity_religion", "Cathar", ("càtar", "albigès", "catharism")),
        ("waldensian", "christianity_religion", "Waldensian", ("valdès", "waldensians")),
        ("ashari", "islam_religion", "Ash'ari", ("sunnita", "sunni", "islam", "musulmà", "musulmana", "ash'ari")),
        ("muwalladi", "islam_religion", "Muwalladi", ("muladí", "islam andalusí", "andalusi islam")),
        ("maturidi", "islam_religion", "Maturidi", ("maturidita",)),
        ("ismaili", "islam_religion", "Isma'ili", ("xiïta", "shia", "ismailita", "fatimid")),
        ("almohadism", "islam_religion", "Almohadism", ("almohade",)),
        ("rabbinism", "judaism_religion", "Rabbinism", ("judaisme", "jueu", "jueva", "jewish", "judaism")),
        ("asatru", "germanic_religion", "Ásatrú", ("paganisme nòrdic", "norse pagan", "odin")),
        ("hellenic_pagan", "hellenism_religion", "Hellenism", ("hel·lenisme", "pagà romà", "hellenic")),
        ("tengri_pagan", "tengrism_religion", "Tengrism", ("tengrisme", "tengri")),
        ("zoroastrian", "zoroastrianism_religion", "Mazdayasna", ("zoroastrisme", "mazdeisme")),
    )
    return tuple(
        ReligionDefinition(
            identifier=identifier,
            religion_family=family,
            display_name=display_name,
            aliases=aliases,
        )
        for identifier, family, display_name, aliases in rows
    )


def build_vanilla_genes() -> tuple[GeneDefinition, ...]:
    color_genes = (
        GeneDefinition("hair_color", GeneCategory.COLOR, "hair_color", "hair_color"),
        GeneDefinition("skin_color", GeneCategory.COLOR, "skin_color", "skin_color"),
        GeneDefinition("eye_color", GeneCategory.COLOR, "eye_color", "eye_color"),
    )
    morph_pairs: tuple[tuple[str, str], ...] = (
        ("gene_chin_forward", "chin_forward"),
        ("gene_chin_height", "chin_height"),
        ("gene_chin_width", "chin_width"),
        ("gene_eye_angle", "eye_angle"),
        ("gene_eye_depth", "eye_depth"),
        ("gene_eye_height", "eye_height"),
        ("gene_eye_distance", "eye_distance"),
        ("gene_eye_shut", "eye_shut"),
        ("gene_forehead_angle", "forehead_angle"),
        ("gene_forehead_brow_height", "forehead_brow_height"),
        ("gene_forehead_roundness", "forehead_roundness"),
        ("gene_forehead_width", "forehead_width"),
        ("gene_forehead_height", "forehead_height"),
        ("gene_head_height", "head_height"),
        ("gene_head_width", "head_width"),
        ("gene_head_profile", "head_profile"),
        ("gene_head_top_height", "head_top_height"),
        ("gene_head_top_width", "head_top_width"),
        ("gene_jaw_angle", "jaw_angle"),
        ("gene_jaw_forward", "jaw_forward"),
        ("gene_jaw_height", "jaw_height"),
        ("gene_jaw_width", "jaw_width"),
        ("gene_mouth_corner_depth", "mouth_corner_depth"),
        ("gene_mouth_corner_height", "mouth_corner_height"),
        ("gene_mouth_forward", "mouth_forward"),
        ("gene_mouth_height", "mouth_height"),
        ("gene_mouth_width", "mouth_width"),
        ("gene_mouth_upper_lip_size", "mouth_upper_lip_size"),
        ("gene_mouth_lower_lip_size", "mouth_lower_lip_size"),
        ("gene_mouth_open", "mouth_open"),
        ("gene_neck_length", "neck_length"),
        ("gene_neck_width", "neck_width"),
        ("gene_bs_cheek_forward", "cheek_forward"),
        ("gene_bs_cheek_height", "cheek_height"),
        ("gene_bs_cheek_width", "cheek_width"),
        ("gene_bs_eye_size", "eye_size"),
        ("gene_bs_eye_upper_lid_size", "eye_upper_lid_size"),
        ("gene_bs_nose_forward", "nose_forward"),
        ("gene_bs_nose_height", "nose_height"),
        ("gene_bs_nose_length", "nose_length"),
        ("gene_bs_nose_nostril_width", "nose_nostril_width"),
        ("gene_bs_nose_profile", "nose_profile"),
        ("gene_bs_nose_ridge_width", "nose_ridge_width"),
        ("gene_bs_nose_size", "nose_size"),
        ("gene_bs_nose_tip_angle", "nose_tip_angle"),
        ("gene_bs_nose_tip_width", "nose_tip_width"),
    )
    morph_genes = tuple(
        GeneDefinition(
            identifier=gene_id,
            category=GeneCategory.MORPH,
            negative_template=f"{stem}_neg",
            positive_template=f"{stem}_pos",
        )
        for gene_id, stem in morph_pairs
    )
    accessory_genes = (
        GeneDefinition(
            identifier="complexion",
            category=GeneCategory.ACCESSORY,
            negative_template="complexion_1",
            positive_template="complexion_1",
            available_templates=(
                "complexion_1",
                "complexion_2",
                "complexion_3",
                "complexion_4",
                "complexion_5",
                "complexion_6",
                "complexion_7",
            ),
        ),
        GeneDefinition(
            identifier="gene_age",
            category=GeneCategory.ACCESSORY,
            negative_template="old_1",
            positive_template="old_1",
            available_templates=("old_1", "old_2", "old_3", "old_4"),
        ),
        GeneDefinition(
            identifier="hairstyles",
            category=GeneCategory.ACCESSORY,
            negative_template="western_hairstyles_straight",
            positive_template="western_hairstyles_straight",
            available_templates=(
                "all_hairstyles",
                "western_hairstyles_straight",
                "western_hairstyles_wavy",
                "western_hairstyles_curly",
                "mena_hairstyles_straight",
                "northern_hairstyles_straight",
                "byzantine_hairstyles_straight",
                "no_hairstyles",
            ),
        ),
        GeneDefinition(
            identifier="beards",
            category=GeneCategory.ACCESSORY,
            negative_template="no_beard",
            positive_template="no_beard",
            available_templates=(
                "no_beard",
                "all_beards",
                "western_beards_straight",
                "western_beards_curly",
                "mena_beards_straight",
                "northern_beards_straight",
            ),
        ),
        GeneDefinition(
            identifier="gene_eyebrows_shape",
            category=GeneCategory.ACCESSORY,
            negative_template="avg_spacing_avg_thickness",
            positive_template="avg_spacing_avg_thickness",
            available_templates=(
                "avg_spacing_avg_thickness",
                "avg_spacing_high_thickness",
                "avg_spacing_low_thickness",
                "far_spacing_avg_thickness",
                "close_spacing_high_thickness",
            ),
        ),
        GeneDefinition(
            identifier="gene_eyebrows_fullness",
            category=GeneCategory.ACCESSORY,
            negative_template="layer_2_avg_thickness",
            positive_template="layer_2_avg_thickness",
            available_templates=(
                "layer_2_avg_thickness",
                "layer_2_high_thickness",
                "layer_2_low_thickness",
            ),
        ),
    )
    return (*color_genes, *morph_genes, *accessory_genes)


def build_default_mod_profiles() -> tuple[ModProfile, ...]:
    vanilla_profile = ModProfile(
        profile_id="vanilla",
        display_name="Vanilla CK3 (Joc Base)",
        description="IDs oficials de cultures, religions i trets del joc base Crusader Kings III.",
    )
    rice_profile = ModProfile(
        profile_id="rice",
        display_name="RICE (Regional Immersion & Cultural Enrichment)",
        description="Compatibilitat d'IDs regionals amb el mod RICE (subcultures mediterrànies, normandes i alpines).",
        culture_overrides={
            "sicilian": "siculo_norman",
            "sardinian": "nuragic_sardinian",
        },
        extra_cultures=(
            CultureDefinition(
                identifier="siculo_norman",
                heritage="latin",
                display_name="Siculo-Norman (RICE)",
                aliases=("sicilià", "sicilian", "siculo-norman"),
            ),
            CultureDefinition(
                identifier="nuragic_sardinian",
                heritage="latin",
                display_name="Sardinian (RICE)",
                aliases=("sard", "sardinian"),
            ),
            CultureDefinition(
                identifier="guanche",
                heritage="berber",
                display_name="Guanche (RICE)",
                aliases=("canari", "guanche"),
            ),
        ),
    )
    historical_figure_profile = ModProfile(
        profile_id="historical_figure",
        display_name="Historical Figure Mod",
        description="Afegeix el tret historical_character i subcultures històriques específiques de la Corona d'Aragó i Europa.",
        extra_cultures=(
            CultureDefinition(
                identifier="valencian",
                heritage="iberian",
                display_name="Valencian (HF)",
                aliases=("valencià", "valenciana", "regne de valència"),
            ),
            CultureDefinition(
                identifier="mallorcan",
                heritage="iberian",
                display_name="Mallorcan (HF)",
                aliases=("mallorquí", "mallorquina", "regne de mallorca"),
            ),
        ),
        extra_traits=(
            TraitDefinition(
                identifier="historical_character",
                category=TraitCategory.FAME,
                display_name="Historical Figure",
            ),
        ),
    )
    return (vanilla_profile, rice_profile, historical_figure_profile)
