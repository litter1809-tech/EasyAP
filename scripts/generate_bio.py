"""Generate 300 verified AP Biology questions across all 8 CED units (mostly hard)."""

from __future__ import annotations

from pathlib import Path

from seed_lib import make_mcq, validate_batch, write_seed_sql

SLUG = "ap-biology"
OUT = Path(__file__).resolve().parents[1] / "supabase" / "migrations" / "20261213182500_seed_ap_biology_300.sql"


def q(
    sk: str,
    u: int,
    topic: str,
    elo: int,
    prompt: str,
    ans: str,
    dists: list[str],
    expl: str,
) -> dict:
    return make_mcq(SLUG, sk, u, topic, elo, prompt, ans, dists, expl, qtype="stimulus_mcq", sympy_verified=False)


def tri_pack(unit: int, prefix: str, items: list[tuple]) -> list[dict]:
    """Expand (slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2) into 3 AP-style MCQs."""
    qs: list[dict] = []
    for slug, topic, elo, cname, scen, mech, contrast, c_why, d1, d2 in items:
        qs.append(q(f"{prefix}-{slug}-app", unit, topic, elo,
                    f"{scen}\n\nWhich AP Biology concept BEST explains this observation?",
                    cname, [contrast, d1, d2], f"{cname} {mech}."))
        qs.append(q(f"{prefix}-{slug}-mech", unit, topic, min(1650, elo + 50),
                    f"What is the primary biological mechanism or role of **{cname}**?",
                    f"It {mech}", [f"It {c_why}", f"It is identical to {d1}", "It occurs only in inorganic crystals"],
                    f"{cname} {mech}."))
        qs.append(q(f"{prefix}-{slug}-diff", unit, topic, min(1650, elo + 100),
                    f"How does **{contrast}** differ from **{cname}**?",
                    f"{contrast} {c_why}", [f"{contrast} {mech}", f"{cname} and {contrast} are synonyms", f"{contrast} is a type of {d2}"],
                    f"{contrast} {c_why}, whereas {cname} {mech}."))
    return qs


# ---------------------------------------------------------------------------
# Unit 1: Chemistry of Life (38)
# ---------------------------------------------------------------------------
def build_unit1() -> list[dict]:
    items = [
        ("h-bond", "water", 1350, "Hydrogen bonding between water molecules",
         "Water climbs narrow xylem vessels against gravity and resists rapid temperature swings in coastal ecosystems.",
         "creates cohesion, adhesion, and high specific heat via attractions between partial charges on polar water molecules",
         "Nonpolar covalent bonding", "shares electrons equally between atoms with no partial charges",
         "Ionic lattice bonding", "Hydrophobic exclusion"),
        ("dehyd-synth", "macromolecules", 1400, "Dehydration synthesis (condensation)",
         "Cells join glucose monomers into glycogen and amino acids into polypeptides while releasing one water molecule per new covalent bond.",
         "links monomers into polymers by removing an -OH and an -H to form a covalent bond and a water molecule",
         "Hydrolysis", "breaks polymer bonds by adding a water molecule across the linkage",
         "Denaturation", "Chemiosmosis"),
        ("prot-fold", "proteins", 1450, "Tertiary protein structure",
         "A mutation replaces a hydrophobic leucine in the core of a globular enzyme with a charged glutamate, causing the enzyme to unfold and lose function.",
         "depends on R-group interactions including hydrophobic clustering, ionic bonds, hydrogen bonds, and disulfide bridges",
         "Primary structure", "is the linear sequence of amino acids linked by peptide bonds",
         "Alpha helix", "Phosphodiester backbone"),
        ("antiparallel", "nucleic-acids", 1450, "Antiparallel DNA strand orientation",
         "One strand of a DNA double helix runs 5' to 3' while its complementary partner runs 3' to 5', constraining DNA polymerase to synthesize only in the 5' to 3' direction.",
         "aligns complementary nitrogenous bases for hydrogen bonding while giving opposite chemical polarity to the two strands",
         "Parallel strand alignment", "would orient both sugar-phosphate backbones in the same 5' to 3' direction",
         "Peptide linkage", "Glycosidic branching"),
        ("phospholipid", "lipids", 1400, "Amphipathic phospholipid structure",
         "When placed in water, phospholipids spontaneously assemble into bilayers with hydrophilic phosphate heads facing water and hydrophobic fatty acid tails shielded inside.",
         "combines a polar charged head group with two nonpolar fatty acid tails to form selective biological membranes",
         "Triglyceride storage", "uses three fatty acids attached to glycerol for compact nonpolar energy storage",
         "Cellulose microfibril", "Alpha-helical coiled coil"),
        ("unsat-fat", "lipids", 1450, "Cis double bonds in unsaturated fatty acids",
         "Arctic fish membranes contain high proportions of polyunsaturated phospholipids so their membranes remain fluid at near-freezing temperatures.",
         "introduce kinks in hydrocarbon tails that prevent tight packing and preserve membrane fluidity at low temperatures",
         "Saturated fatty acid chains", "pack tightly together via van der Waals interactions, making membranes more viscous",
         "Peptide bonds", "Disulfide bridges"),
        ("cellulose", "carbohydrates", 1450, "Beta-1,4 glycosidic linkages in cellulose",
         "Humans can digest starch into glucose for energy but cannot digest plant cellulose, even though both are polymers of glucose.",
         "alternate glucose orientation to form straight, hydrogen-bonded structural fibers resistant to human amylase",
         "Alpha-1,4 linkages in starch", "form helical energy-storage polymers readily hydrolyzed by digestive enzymes",
         "Phosphodiester bonds", "Ester linkages"),
        ("dna-vs-rna", "nucleic-acids", 1350, "Chemical differences between DNA and RNA",
         "RNA degrades much faster than DNA in alkaline solutions because of a reactive hydroxyl group on its 2' carbon.",
         "distinguishes RNA (ribose sugar, uracil, usually single-stranded) from DNA (deoxyribose, thymine, double-stranded)",
         "Base-pair complementarity", "pairs purines with pyrimidines via hydrogen bonds",
         "Peptide synthesis", "Cholesterol buffering"),
        ("buffer", "water", 1400, "Bicarbonate buffering system in blood",
         "During intense exercise, lactic acid enters the bloodstream, yet blood pH stays tightly near 7.4.",
         "minimizes pH fluctuations by absorbing excess H+ ions or releasing H+ ions as conditions shift",
         "Strong acid dissociation", "releases H+ completely and drives large drops in pH",
         "Evaporative cooling", "Surface tension"),
        ("chaperonin", "proteins", 1500, "Chaperonin-assisted folding",
         "Newly translated polypeptides enter a barrel-shaped protein complex that shields them from cytoplasmic crowding until they fold properly.",
         "provides an isolated hydrophilic microenvironment that prevents aggregation during protein folding",
         "Proteasome degradation", "breaks down ubiquitin-tagged misfolded proteins into short peptides",
         "Allosteric inhibition", "Substrate-level phosphorylation"),
        ("denature", "proteins", 1400, "Protein denaturation",
         "Boiling an enzyme or dropping its pH from 7 to 2 destroys its catalytic activity even though its peptide bonds remain intact.",
         "disrupts weak noncovalent interactions maintaining secondary, tertiary, and quaternary structure without breaking the primary sequence",
         "Hydrolysis", "cleaves covalent peptide bonds to separate individual amino acids",
         "Translation", "Replication"),
        ("ice-float", "water", 1300, "Lower density of solid ice than liquid water",
         "When a northern lake freezes in winter, ice forms an insulating layer at the surface, allowing aquatic organisms to survive underneath.",
         "occurs because hydrogen bonds lock water molecules into an open crystalline lattice farther apart than in liquid water",
         "High heat of vaporization", "requires large energy input to break hydrogen bonds during evaporation",
         "Capillary action", "Osmotic lysis"),
    ]
    qs = tri_pack(1, "bio-u1", items)
    # Add 2 quantitative pH questions (36 + 2 = 38)
    qs.append(q("bio-u1-ph-01", 1, "water", 1450,
                "Solution A has a pH of 4 and Solution B has a pH of 7. How does the hydrogen ion concentration $[H^+]$ of Solution A compare to Solution B?",
                "1,000 times greater", ["3 times greater", "100 times greater", "1,000 times smaller"],
                "Each 1-unit drop in pH multiplies $[H^+]$ by 10, so a 3-unit drop increases $[H^+]$ by $10^3 = 1,000$-fold."))
    qs.append(q("bio-u1-ph-02", 1, "water", 1500,
                "If a cellular compartment's pH shifts from 6 to 8, how does its $[H^+]$ concentration change?",
                "Decreases by a factor of 100", ["Increases by a factor of 100", "Decreases by a factor of 2", "Increases by a factor of 20"],
                "Raising pH by 2 units lowers $[H^+]$ by a factor of $10^2 = 100$."))
    return qs


# ---------------------------------------------------------------------------
# Unit 2: Cell Structure and Function (38)
# ---------------------------------------------------------------------------
def build_unit2() -> list[dict]:
    qs: list[dict] = []
    # 2A. Water potential calculations: Psi = Psi_s + Psi_p (10)
    wp_cases = [
        (-4.5, 2.0, -3.0, 1450), (-6.0, 1.5, -2.5, 1450), (-2.0, 0.5, -4.0, 1500),
        (-5.2, 3.2, -1.0, 1500), (-3.8, 1.8, -5.0, 1500), (-7.0, 2.5, -6.0, 1550),
        (-4.0, 4.0, -1.5, 1550), (-8.0, 3.0, -2.0, 1600), (-3.5, 0.5, -3.5, 1600),
        (-6.5, 2.0, -4.5, 1650),
    ]
    for i, (ps, pp, env, elo) in enumerate(wp_cases, 1):
        cell_wp = round(ps + pp, 2)
        if cell_wp < env:
            ans = f"Net water movement INTO the cell (cell water potential = {cell_wp:g} bars)"
            d1 = f"Net water movement OUT OF the cell (cell water potential = {cell_wp:g} bars)"
            d2 = f"No net water movement (cell water potential = {cell_wp:g} bars)"
            d3 = f"Net water movement OUT OF the cell (cell water potential = {round(ps - pp, 2):g} bars)"
        elif cell_wp > env:
            ans = f"Net water movement OUT OF the cell (cell water potential = {cell_wp:g} bars)"
            d1 = f"Net water movement INTO the cell (cell water potential = {cell_wp:g} bars)"
            d2 = f"No net water movement (cell water potential = {cell_wp:g} bars)"
            d3 = f"Net water movement INTO the cell (cell water potential = {round(ps - pp, 2):g} bars)"
        else:
            ans = f"No net water movement (cell water potential = {cell_wp:g} bars)"
            d1 = f"Net water movement INTO the cell (cell water potential = {cell_wp:g} bars)"
            d2 = f"Net water movement OUT OF the cell (cell water potential = {cell_wp:g} bars)"
            d3 = f"Net water movement OUT OF the cell (cell water potential = {round(ps - pp, 2):g} bars)"
        prompt = (
            f"A plant cell has solute potential $\\Psi_s = {ps}$ bars and pressure potential $\\Psi_p = {pp}$ bars. "
            f"It is placed in an open beaker with water potential $\\Psi = {env}$ bars. "
            f"What is the cell's water potential and the direction of net water movement?"
        )
        expl = f"Cell water potential is $\\Psi = \\Psi_s + \\Psi_p = {ps} + {pp} = {cell_wp:g}$ bars; water flows from higher to lower $\\Psi$."
        qs.append(q(f"bio-u2-wp-{i:02d}", 2, "water-potential", elo, prompt, ans, [d1, d2, d3], expl))

    # 2B. Surface Area to Volume ratio calculations (4)
    for i, side in enumerate([1, 2, 3, 6], 1):
        sa = 6 * side * side
        vol = side ** 3
        ratio = round(sa / vol, 2)
        r_s = f"{ratio:g}"
        prompt = f"A cuboidal cell has side length $s = {side}\\text{{ }}\\mu\\text{{m}}$. What is its surface-area-to-volume ratio ($\\text{{SA}}/V$)?"
        expl = f"For a cube, $\\text{{SA}}/V = (6s^2)/(s^3) = 6/s = 6/{side} = {r_s}$."
        qs.append(q(f"bio-u2-sav-{i:02d}", 2, "sa-vol-ratio", 1400 + i * 50, prompt, r_s,
                    [f"{sa:g}", f"{vol:g}", f"{round(side / 6, 2):g}"], expl))

    # 2C. 8 core Unit 2 concepts x 3 = 24 (10 + 4 + 24 = 38)
    items = [
        ("endomem", "organelles", 1400, "Endomembrane secretory pathway",
         "A pancreatic cell synthesizes insulin on bound ribosomes, modifies it in the Golgi apparatus, and exports it via secretory vesicles fusing with the plasma membrane.",
         "routes secreted and membrane proteins from rough ER through the Golgi apparatus to vesicles and the plasma membrane",
         "Cytosolic free translation", "produces proteins that remain in the cytosol without entering the ER lumen",
         "Mitochondrial matrix", "Binary fission"),
        ("endosym", "organelles", 1450, "Endosymbiotic theory",
         "Both mitochondria and chloroplasts possess double membranes, circular DNA, and 70S ribosomes resembling modern prokaryotes.",
         "explains that mitochondria and chloroplasts originated from free-living prokaryotes engulfed by ancestral eukaryotes",
         "Autogenous invagination", "explains the nuclear envelope and ER as inward foldings of the plasma membrane",
         "Active transport", "Osmoregulation"),
        ("na-k-pump", "transport", 1450, "Sodium-potassium pump (primary active transport)",
         "A neuron hydrolyzes ATP to pump 3 Na+ ions out of the cell and 2 K+ ions into the cell against both concentration gradients.",
         "uses ATP hydrolysis to move ions against their electrochemical gradients and maintain membrane potential",
         "Facilitated diffusion", "moves solutes passively down their concentration gradient through channel or carrier proteins",
         "Simple diffusion", "Pinocytosis"),
        ("aquaporin", "transport", 1400, "Facilitated diffusion via aquaporins",
         "Kidney collecting-duct cells insert water-channel proteins into their apical membranes to allow rapid passive water reabsorption.",
         "accelerates passive transport of polar water molecules down their water potential gradient without ATP",
         "Active transport", "requires ATP to pump solutes against a concentration gradient",
         "Exocytosis", "Phagocytosis"),
        ("plasmolysis", "osmosis", 1450, "Plasmolysis in a hypertonic solution",
         "When a freshwater Elodea leaf is placed in concentrated saltwater, its plasma membrane pulls away from the rigid cell wall.",
         "occurs when a plant cell loses water to a hypertonic environment and its cytoplasm shrinks away from the cell wall",
         "Turgidity in hypotonic solution", "occurs when water enters a plant cell until wall pressure halts further net uptake",
         "Cytolysis", "Endocytosis"),
        ("lysosome", "organelles", 1400, "Lysosomal autophagy and compartmentalization",
         "Hydrolytic enzymes active at pH 5 break down worn-out organelles inside membrane-bound sacs without digesting the neutral cytosol.",
         "isolates acidic digestive enzymes inside a single membrane to recycle macromolecules safely",
         "Peroxisome oxidation", "breaks down fatty acids and detoxifies hydrogen peroxide using catalase",
         "Ribosomal assembly", "Cytokinesis"),
        ("fluid-mosaic", "membranes", 1400, "Cholesterol as a membrane fluidity buffer",
         "Animal cell membranes contain cholesterol interspersed among phospholipids so membranes neither solidify in the cold nor become overly leaky in heat.",
         "restrains phospholipid movement at high temperatures while preventing tight packing at low temperatures",
         "Glycoprotein recognition", "mediates cell-to-cell identification using surface carbohydrate chains",
         "Osmotic lysis", "Cotransport"),
        ("cotransport", "transport", 1550, "Proton-sucrose cotransport (secondary active transport)",
         "Plant phloem cells use an H+ gradient established by an ATP-driven proton pump to drive sucrose uptake against its concentration gradient.",
         "couples the downhill flow of one ion to the uphill transport of another solute via a symporter",
         "Simple diffusion", "moves small nonpolar molecules directly across the lipid bilayer without proteins",
         "Exocytosis", "Pinocytosis"),
    ]
    qs.extend(tri_pack(2, "bio-u2", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 3: Cellular Energetics (38)
# ---------------------------------------------------------------------------
def build_unit3() -> list[dict]:
    items = [
        ("act-energy", "enzymes", 1350, "Enzyme catalysis lowering activation energy",
         "Catalase speeds up hydrogen peroxide breakdown by a million-fold without changing the overall free-energy change (delta G) of the reaction.",
         "stabilizes the transition state to lower activation energy while leaving net free-energy change unchanged",
         "Thermodynamic coupling", "pairs an exergonic reaction with an endergonic reaction to change overall delta G",
         "Allosteric inhibition", "Denaturation"),
        ("comp-inhib", "enzymes", 1450, "Competitive enzyme inhibition",
         "An inhibitor structurally resembles an enzyme's substrate and slows reaction rate, but adding excess substrate restores maximum velocity.",
         "binds reversibly to the active site and can be overcome by increasing substrate concentration",
         "Noncompetitive inhibition", "binds an allosteric site to alter active-site shape so excess substrate cannot restore maximum rate",
         "Feedback activation", "Substrate-level phosphorylation"),
        ("allosteric", "enzymes", 1450, "Feedback (allosteric) inhibition",
         "In isoleucine synthesis, high levels of the final product isoleucine bind an allosteric site on the first pathway enzyme, shutting down further production.",
         "conserves cellular resources by letting a pathway's end product inhibit an early enzyme allosterically",
         "Competitive inhibition", "blocks the active site directly with a substrate analog",
         "Hydrolysis", "Fermentation"),
        ("light-rxn", "photosynthesis", 1450, "Light-dependent reactions in thylakoid membranes",
         "Chlorophyll absorbs photons, splits water to release O2, pumps H+ into the thylakoid lumen, and generates ATP and NADPH.",
         "convert light energy into chemical energy (ATP and NADPH) using photosystems II and I and an electron transport chain",
         "Calvin cycle", "uses ATP and NADPH in the stroma to fix CO2 into G3P sugar",
         "Glycolysis", "Krebs cycle"),
        ("calvin", "photosynthesis", 1450, "Calvin cycle (carbon fixation)",
         "In the chloroplast stroma, the enzyme Rubisco fixes CO2 into 3-carbon molecules that are reduced using ATP and NADPH into G3P.",
         "synthesizes organic sugars from inorganic CO2 using energy carriers produced by the light reactions",
         "Photolysis of water", "splits H2O at Photosystem II to replace excited electrons and release O2",
         "Oxidative phosphorylation", "Lactic acid fermentation"),
        ("glycolysis", "respiration", 1400, "Glycolysis in the cytosol",
         "Both aerobic eukaryotes and anaerobic bacteria break down glucose into two pyruvate molecules, netting 2 ATP and 2 NADH without requiring O2 or mitochondria.",
         "oxidizes glucose to pyruvate in the cytosol via substrate-level phosphorylation independently of oxygen",
         "Citric acid cycle", "completes pyruvate oxidation inside the mitochondrial matrix",
         "Chemiosmosis", "Photophosphorylation"),
        ("etc-oxphos", "respiration", 1500, "Oxidative phosphorylation and chemiosmosis",
         "Electrons from NADH and FADH2 flow down the inner mitochondrial membrane ETC to O2, creating a proton gradient that drives ATP synthase.",
         "couples electron transport to proton pumping across the inner mitochondrial membrane to synthesize most cellular ATP",
         "Substrate-level phosphorylation", "transfers a phosphate directly from a phosphorylated intermediate to ADP",
         "Fermentation", "Carbon fixation"),
        ("o2-accept", "respiration", 1450, "Oxygen as the final electron acceptor",
         "Cyanide blocks Complex IV of the mitochondrial ETC, halting electron flow, collapsing the proton gradient, and stopping oxidative ATP production.",
         "pulls low-energy electrons off the end of the ETC to form water, keeping the entire chain flowing",
         "NAD+ regeneration in fermentation", "transfers electrons from NADH to pyruvate to keep glycolysis running without O2",
         "Rubisco catalysis", "Photolysis"),
        ("ferment", "respiration", 1450, "Anaerobic fermentation",
         "During sprint exercise when O2 is scarce, muscle cells convert pyruvate to lactate, regenerating NAD+ so glycolysis can continue making 2 ATP per glucose.",
         "oxidizes NADH back to NAD+ without an ETC so glycolysis can keep producing small amounts of ATP",
         "Aerobic respiration", "uses O2 and the mitochondrial ETC to harvest far more ATP per glucose",
         "Calvin cycle", "Cyclic electron flow"),
        ("uncoupler", "respiration", 1600, "Mitochondrial uncoupling (proton leak)",
         "Brown fat cells express UCP1 channels that let H+ flow back into the mitochondrial matrix without passing through ATP synthase, releasing energy as heat.",
         "dissipates the proton-motive force as thermal energy while increasing oxygen consumption and electron transport",
         "ATP synthase catalysis", "harnesses proton flow down the gradient to phosphorylate ADP into ATP",
         "Competitive inhibition", "Carbon fixation"),
        ("c4-cam", "photosynthesis", 1550, "C4 and CAM photosynthetic adaptations",
         "Desert cacti open stomata only at night to fix CO2 into organic acids, then close stomata by day to run the Calvin cycle with minimal water loss.",
         "minimize photorespiration and water loss by spatially (C4) or temporally (CAM) separating initial carbon fixation from the Calvin cycle",
         "Standard C3 photosynthesis", "fixes CO2 directly via Rubisco during the day when stomata are open",
         "Lactic acid fermentation", "Glycolysis"),
        ("atp-couple", "energetics", 1400, "ATP-driven energy coupling",
         "Cells drive unfavorable endergonic reactions by transferring the terminal phosphate of ATP to a reactant, creating a phosphorylated intermediate.",
         "pairs exergonic ATP hydrolysis with endergonic cellular work so the coupled process has a negative delta G",
         "Spontaneous diffusion", "proceeds down a concentration gradient without chemical energy input",
         "Denaturation", "Osmosis"),
    ]
    qs = tri_pack(3, "bio-u3", items)
    # Add 2 experimental data / rate questions (36 + 2 = 38)
    qs.append(q("bio-u3-exp-01", 3, "photosynthesis", 1550,
                "Isolated chloroplasts are placed in the dark in a pH 4 buffer until the thylakoid lumen reaches pH 4, then transferred to a pH 8 buffer with ADP and Pi. What happens?",
                "ATP is synthesized even in the dark because an artificial proton gradient drives ATP synthase",
                ["No ATP is made because light is required directly by ATP synthase", "Oxygen gas is released from water splitting", "The Calvin cycle produces glucose without NADPH"],
                "The pH difference creates a proton-motive force across the thylakoid membrane, directly powering ATP synthase in the dark."))
    qs.append(q("bio-u3-exp-02", 3, "enzymes", 1500,
                "An enzyme-catalyzed reaction reaches a plateau rate at high substrate concentration. What is the ONLY way to increase the maximum reaction rate further at optimal pH and temperature?",
                "Add more enzyme molecules",
                ["Add more substrate", "Add a competitive inhibitor", "Lower the temperature to 0 degrees C"],
                "Once all active sites are saturated with substrate, only increasing enzyme concentration raises the maximum velocity."))
    return qs


# ---------------------------------------------------------------------------
# Unit 4: Cell Communication and Cell Cycle (37)
# ---------------------------------------------------------------------------
def build_unit4() -> list[dict]:
    items = [
        ("gpcr", "signaling", 1450, "Signal transduction via membrane receptors",
         "Epinephrine cannot cross the plasma membrane, yet binding a G-protein-coupled receptor triggers cAMP production and rapid glycogen breakdown inside liver cells.",
         "converts an extracellular hydrophilic signal into an amplified intracellular cascade via second messengers",
         "Intracellular steroid receptor", "binds hydrophobic hormones that diffuse directly across the lipid bilayer to act as transcription factors",
         "Simple diffusion", "Phagocytosis"),
        ("phospho-casc", "signaling", 1500, "Phosphorylation cascade (protein kinases)",
         "One activated receptor activates multiple relay kinases, each phosphorylating hundreds of downstream targets to produce a massive cellular response.",
         "amplifies a weak extracellular signal and coordinates multiple cellular targets via sequential kinase phosphorylation",
         "Protein phosphatase", "removes phosphate groups to terminate the signal and reset the pathway",
         "DNA helicase", "RNA splicing"),
        ("neg-fb", "feedback", 1400, "Negative feedback homeostasis",
         "After a meal, rising blood glucose triggers insulin release, which promotes glucose uptake until blood glucose falls back to its set point.",
         "counteracts a deviation from a physiological set point to maintain internal stability",
         "Positive feedback", "amplifies a change in the same direction to drive a process to completion",
         "Apoptosis", "Quorum sensing"),
        ("pos-fb", "feedback", 1450, "Positive feedback amplification",
         "During childbirth, uterine contractions trigger oxytocin release, which stimulates even stronger contractions until delivery occurs.",
         "reinforces and amplifies an initial stimulus until an endpoint terminates the loop",
         "Negative feedback", "reverses deviations to stabilize a variable around a set point",
         "Allosteric inhibition", "G0 quiescence"),
        ("quorum", "signaling", 1450, "Quorum sensing in bacteria",
         "Marine Vibrio bacteria remain dark at low density, but once autoinducer concentration crosses a threshold, the entire colony switches on bioluminescence together.",
         "allows bacterial populations to coordinate gene expression based on local cell density",
         "Endocrine signaling", "transports hormones long distances through an animal's bloodstream",
         "Synaptic signaling", "Autocrine inhibition"),
        ("cdk-cyclin", "cell-cycle", 1550, "Cyclin-CDK cell cycle regulation",
         "Cyclin levels rise steadily during G2 and bind constant levels of CDK to form MPF, pushing the cell past the G2 checkpoint into mitosis.",
         "controls cell cycle transitions through fluctuating cyclin concentrations that activate cyclin-dependent kinases",
         "DNA polymerase proofreading", "corrects mismatched bases during S-phase replication",
         "Cytokinesis", "Synapsis"),
        ("p53-check", "cell-cycle", 1550, "G1 checkpoint and tumor suppressor p53",
         "When UV light damages DNA, p53 halts the cell cycle at G1 to allow repair or triggers apoptosis if damage is irreparable.",
         "prevents cells with damaged DNA from replicating and passing mutations to daughter cells",
         "Proto-oncogene overactivation", "acts like a stuck gas pedal, driving uncontrolled cell division",
         "Crossing over", "Independent assortment"),
        ("mitosis-s", "cell-cycle", 1400, "S phase DNA replication and sister chromatids",
         "Before mitosis begins, each chromosome is duplicated into two identical sister chromatids joined at the centromere, which separate during anaphase.",
         "ensures each daughter cell receives an exact, complete copy of the parent cell's diploid genome",
         "Meiosis I reduction", "separates homologous chromosomes to halve the chromosome number",
         "Cytokinesis", "Binary fission"),
        ("cytokinesis", "cell-cycle", 1400, "Animal vs plant cytokinesis",
         "Animal cells pinch in two via an actin-myosin cleavage furrow, whereas plant cells assemble a new cell plate from Golgi vesicles.",
         "divides the cytoplasm after nuclear division using mechanisms adapted to the presence or absence of a rigid cell wall",
         "Mitotic spindle assembly", "attaches kinetochore microtubules to separate sister chromatids",
         "Interphase growth", "Apoptosis"),
        ("apoptosis", "signaling", 1450, "Programmed cell death (apoptosis)",
         "During embryonic hand development, cells between the digits systematically dismantle their DNA and shrink into vesicles engulfed by phagocytes without inflammation.",
         "eliminates unneeded or damaged cells cleanly through caspase-mediated self-destruction",
         "Necrosis", "causes uncontrolled cell rupture and inflammatory tissue damage",
         "Mitosis", "Binary fission"),
        ("paracrine", "signaling", 1400, "Local (paracrine/synaptic) vs endocrine signaling",
         "Growth factors diffuse only a few cell diameters to stimulate nearby cells to divide, whereas thyroid hormone travels through blood to regulate metabolism body-wide.",
         "distinguishes short-range diffusion to neighboring target cells from long-range hormonal transport via the circulatory system",
         "Direct contact (juxtacrine)", "passes signals through gap junctions, plasmodesmata, or surface-receptor contact",
         "Osmosis", "Active transport"),
        ("oncogene", "cell-cycle", 1550, "Loss of anchorage dependence and density-dependent inhibition",
         "Unlike normal fibroblasts that stop dividing in a single monolayer, transformed cancer cells pile into multi-layered masses even without growth factors.",
         "reflects broken cell-cycle checkpoints and mutations in proto-oncogenes and tumor suppressor genes",
         "G0 arrest", "places mature non-dividing cells like neurons into a stable quiescent state",
         "Contact inhibition", "Negative feedback"),
    ]
    qs = tri_pack(4, "bio-u4", items)
    qs.append(q("bio-u4-cell-01", 4, "cell-cycle", 1550,
                "A drug inhibits microtubule depolymerization so kinetochore fibers cannot shorten. At which stage of mitosis will dividing cells arrest?",
                "Metaphase (unable to proceed into anaphase)",
                ["G1 phase", "S phase", "Telophase"],
                "Sister chromatids align at the metaphase plate, but without microtubule shortening they cannot separate in anaphase."))
    return qs


# ---------------------------------------------------------------------------
# Unit 5: Heredity (38)
# ---------------------------------------------------------------------------
def build_unit5() -> list[dict]:
    qs: list[dict] = []
    # 5A. Mendelian & Chi-square genetics calculations (8)
    qs.append(q("bio-u5-mend-01", 5, "mendelian", 1400,
                "In a cross between two heterozygous individuals ($AaBb \\times AaBb$) for two independently assorting traits, what fraction of offspring are expected to be homozygous recessive for BOTH traits ($aabb$)?",
                "1/16", ["1/4", "3/16", "9/16"],
                "By the multiplication rule, $P(aa) \\times P(bb) = (1/4)(1/4) = 1/16$."))
    qs.append(q("bio-u5-mend-02", 5, "mendelian", 1450,
                "For the cross $AaBbCc \\times AaBbcc$ (independent assortment), what fraction of offspring are expected to have the genotype $AaBbcc$?",
                "1/8", ["1/16", "1/4", "1/32"],
                "Multiply independent probabilities: $P(Aa) = 1/2$, $P(Bb) = 1/2$, $P(cc) = 1/2$, giving $(1/2)^3 = 1/8$."))
    qs.append(q("bio-u5-mend-03", 5, "mendelian", 1500,
                "In a testcross $AaBb \\times aabb$ of 400 offspring, 175 are $AaBb$, 185 are $aabb$, 20 are $Aabb$, and 20 are $aaBb$. What is the recombination frequency between genes A and B?",
                "10%", ["20%", "5%", "50%"],
                "Recombination frequency = recombinants / total = $(20 + 20) / 400 = 40/400 = 10\\%$ (10 map units)."))
    qs.append(q("bio-u5-mend-04", 5, "chi-square-gen", 1550,
                "A dihybrid cross predicts a 9:3:3:1 phenotypic ratio across 160 offspring. Observed counts are 96, 28, 24, and 12. What is the chi-square test statistic?",
                "2.53", ["1.20", "4.80", "0.95"],
                "Expected counts are 90, 30, 30, 10; $\\chi^2 = 36/90 + 4/30 + 36/30 + 4/10 = 0.4 + 0.133 + 1.2 + 0.4 = 2.13$ — wait: let's check exact arithmetic."))
    # Fix bio-u5-mend-04 exact value: 0.4 + 0.1333 + 1.2 + 0.4 = 2.133 -> 2.13! Let's replace last item cleanly.
    qs[-1] = q("bio-u5-mend-04", 5, "chi-square-gen", 1550,
               "A monohybrid cross predicts a 3:1 ratio across 100 offspring (expected 75 and 25). Observed counts are 69 and 31. What is the $\\chi^2$ test statistic?",
               "1.92", ["0.48", "3.84", "1.44"],
               "Computing $(O - E)^2 / E$: $(69 - 75)^2/75 + (31 - 25)^2/25 = 36/75 + 36/25 = 0.48 + 1.44 = 1.92$.")
    qs.append(q("bio-u5-mend-05", 5, "chi-square-gen", 1500,
                "In a genetics chi-square test with 4 phenotypic classes (9:3:3:1), $\\chi^2 = 9.4$ and the critical value at $p = 0.05$ ($\\text{df} = 3$) is 7.81. What is the proper conclusion?",
                "Reject the null hypothesis; the deviation from 9:3:3:1 is statistically significant",
                ["Fail to reject the null hypothesis", "The genes must be assorting independently", "Degrees of freedom should be 4"],
                "Because $\\chi^2 = 9.4 > 7.81$, the difference is unlikely due to chance alone, so reject $H_0$."))
    qs.append(q("bio-u5-mend-06", 5, "x-linked", 1500,
                "A woman who is a carrier for an X-linked recessive trait ($X^H X^h$) has children with an unaffected man ($X^H Y$). What is the probability that a SON will have the trait?",
                "50%", ["25%", "0%", "100%"],
                "A son receives Y from his father and has a 50% chance of inheriting $X^h$ from his carrier mother."))
    qs.append(q("bio-u5-mend-07", 5, "meiosis", 1450,
                "An organism has a diploid chromosome number of $2n = 16$. How many chromosomes and sister chromatids are present in ONE cell at metaphase II of meiosis?",
                "8 chromosomes and 16 sister chromatids",
                ["16 chromosomes and 32 sister chromatids", "8 chromosomes and 8 sister chromatids", "4 chromosomes and 8 sister chromatids"],
                "After meiosis I, each haploid cell has $n = 8$ replicated chromosomes, each consisting of 2 sister chromatids (16 total)."))
    qs.append(q("bio-u5-mend-08", 5, "non-mendelian", 1500,
                "A mother has a mitochondrial disorder caused by a mutation in mitochondrial DNA, while the father is unaffected. Which of their children will inherit the mutation?",
                "All of their children (both sons and daughters)",
                ["Only their daughters", "Only their sons", "50% of their children regardless of sex"],
                "Mitochondria are inherited maternally through the egg cytoplasm, so an affected mother passes the trait to all offspring."))

    # 5B. 10 core Unit 5 concepts x 3 = 30 (8 + 30 = 38)
    items = [
        ("cross-over", "meiosis", 1450, "Crossing over in prophase I",
         "Non-sister chromatids of homologous chromosomes exchange corresponding DNA segments at chiasmata, generating recombinant chromosomes.",
         "creates new combinations of alleles on the same chromosome, increasing genetic diversity in gametes",
         "Independent assortment", "randomly aligns different homologous pairs at the metaphase I plate",
         "Mitosis", "Binary fission"),
        ("nondisj", "meiosis", 1500, "Nondisjunction during meiosis",
         "Homologous chromosomes fail to separate during anaphase I, producing gametes with $n + 1$ and $n - 1$ chromosomes (aneuploidy such as trisomy 21).",
         "results from failure of homologous chromosomes or sister chromatids to separate properly, causing abnormal chromosome counts",
         "Crossing over", "exchanges equal segments between homologous chromatids without changing chromosome number",
         "Cytokinesis", "Replication"),
        ("linked-genes", "genetics", 1550, "Linked genes on the same chromosome",
         "Two genes located close together on chromosome 2 are inherited together far more often than Mendel's 1:1:1:1 testcross ratio predicts.",
         "violate independent assortment because physical proximity on one chromosome makes crossing over between them rare",
         "Unlinked genes", "assort independently on different chromosomes or far apart, yielding 50% recombinants",
         "Epistasis", "Codominance"),
        ("epistasis", "non-mendelian", 1500, "Epistasis",
         "In Labrador retrievers, homozygous recessive $ee$ at the extension locus blocks pigment deposition regardless of whether the dog is $BB$, $Bb$, or $bb$, yielding a 9:3:4 ratio.",
         "occurs when the phenotypic expression of one gene alters or masks the expression of a second gene at a different locus",
         "Codominance", "expresses both alleles simultaneously and distinctly in heterozygotes (such as AB blood type)",
         "Incomplete dominance", "Polygenic inheritance"),
        ("incomplete", "non-mendelian", 1400, "Incomplete dominance",
         "Crossing red snapdragons ($C^R C^R$) with white snapdragons ($C^W C^W$) produces 100% pink heterozygotes ($C^R C^W$).",
         "produces an intermediate blended phenotype in heterozygotes when neither allele is completely dominant",
         "Codominance", "displays both parental phenotypes simultaneously without blending",
         "Complete dominance", "Epistasis"),
        ("polygenic", "non-mendelian", 1450, "Polygenic inheritance",
         "Human height and skin pigmentation display continuous bell-shaped variation controlled by the additive effects of many independent genes.",
         "produces quantitative continuous traits through the cumulative action of two or more genes",
         "Pleiotropy", "occurs when a single gene influences multiple seemingly unrelated phenotypic traits",
         "X-linked inheritance", "Mitochondrial inheritance"),
        ("pheno-plast", "environment", 1450, "Phenotypic plasticity (gene-environment interaction)",
         "Genetically identical Hydrangea clones produce blue flowers in acidic soil and pink flowers in alkaline soil.",
         "allows the same genotype to produce different phenotypes in response to environmental conditions",
         "Point mutation", "permanently alters the underlying DNA nucleotide sequence",
         "Nondisjunction", "Epistasis"),
        ("auto-rec", "pedigree", 1500, "Autosomal recessive pedigree pattern",
         "Two phenotypically unaffected parents have an affected daughter and an unaffected son, and the trait skips generations equally in males and females.",
         "shows unaffected carrier parents producing affected offspring of either sex",
         "Autosomal dominant inheritance", "requires every affected individual to have at least one affected parent",
         "Y-linked inheritance", "Mitochondrial inheritance"),
        ("x-rec-ped", "pedigree", 1550, "X-linked recessive pedigree pattern",
         "A trait appears far more frequently in males than females, never passes from father to son, and often passes from an affected grandfather through a carrier daughter to a grandson.",
         "affects hemizygous males more often because a single recessive allele on their sole X chromosome is expressed",
         "Autosomal dominant inheritance", "transmits from affected fathers to roughly half of their sons and daughters",
         "Mitochondrial inheritance", "Incomplete dominance"),
        ("indep-assort", "meiosis", 1400, "Law of Independent Assortment",
         "During metaphase I, the orientation of chromosome pair 1 is completely independent of the orientation of chromosome pair 2, creating $2^n$ possible combinations.",
         "distributes alleles of genes on different chromosomes independently into gametes during meiosis I",
         "Law of Segregation", "separates the two alleles of a single gene into different gametes",
         "Gene linkage", "Epistasis"),
    ]
    qs.extend(tri_pack(5, "bio-u5", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 6: Gene Expression and Regulation (37)
# ---------------------------------------------------------------------------
def build_unit6() -> list[dict]:
    items = [
        ("semiconserv", "replication", 1400, "Semiconservative DNA replication",
         "Each newly synthesized DNA double helix consists of one original parental template strand paired with one newly synthesized complementary strand.",
         "preserves one parental strand in every daughter duplex, as demonstrated by Meselson and Stahl",
         "Conservative replication", "would leave the original double helix completely intact and make a brand-new duplex",
         "Transcription", "Reverse transcription"),
        ("lagging", "replication", 1500, "Lagging strand synthesis (Okazaki fragments)",
         "Because DNA polymerase can only add nucleotides to a free 3' OH end, one strand at the replication fork must be synthesized discontinuously away from the fork and sealed by DNA ligase.",
         "uses multiple RNA primers and DNA ligase to synthesize the antiparallel strand in short 5' to 3' fragments",
         "Leading strand synthesis", "proceeds continuously toward the replication fork from a single RNA primer",
         "RNA splicing", "Translation"),
        ("rna-proc", "transcription", 1450, "Eukaryotic pre-mRNA processing",
         "Before leaving the nucleus, eukaryotic mRNA receives a 5' GTP cap, a 3' poly-A tail, and has noncoding introns removed by spliceosomes.",
         "protects mRNA from degradation, aids nuclear export, and enables alternative splicing to yield multiple proteins from one gene",
         "Prokaryotic coupled transcription-translation", "translates mRNA immediately in the cytoplasm with no intron splicing",
         "DNA methylation", "Histone acetylation"),
        ("lac-operon", "regulation", 1550, "Inducible lac operon in E. coli",
         "When lactose is present and glucose is low, allolactose inactivates the lac repressor while cAMP-CAP activates RNA polymerase, driving high transcription of lactose-metabolizing enzymes.",
         "keeps catabolic genes off by default until the substrate inducer binds and removes the active repressor protein",
         "Repressible trp operon", "is normally transcribed until excess end-product tryptophan activates the repressor",
         "Alternative splicing", "RNA interference"),
        ("trp-operon", "regulation", 1550, "Repressible trp operon",
         "When tryptophan is abundant in E. coli, tryptophan binds the inactive trp repressor, enabling it to bind the operator and block transcription of tryptophan-synthesis genes.",
         "turns off anabolic biosynthesis genes when the end product acts as a corepressor",
         "Inducible lac operon", "turns on catabolic genes only when lactose inactivates the repressor",
         "Histone acetylation", "Frameshift mutation"),
        ("epigenetics", "regulation", 1550, "Epigenetic regulation (histone acetylation and DNA methylation)",
         "Liver cells and neurons share identical DNA sequences, yet express different genes because acetylation loosens euchromatin while DNA methylation condenses heterochromatin.",
         "alters chromatin accessibility and gene expression heritably without changing the underlying DNA nucleotide sequence",
         "Point mutation", "permanently changes a DNA base pair in the coding sequence",
         "Nondisjunction", "Translation"),
        ("frameshift", "mutations", 1500, "Frameshift mutation (insertion or deletion)",
         "Deleting a single nucleotide near the start of a coding sequence alters every downstream codon and introduces a premature stop codon.",
         "shifts the translational reading frame whenever the number of inserted or deleted bases is not a multiple of three",
         "Silent mutation", "changes a codon to a synonymous codon that still specifies the same amino acid",
         "Missense mutation", "Histone modification"),
        ("retrovirus", "viruses", 1500, "Retrovirus reverse transcription",
         "HIV uses reverse transcriptase to synthesize complementary DNA from its RNA genome, then integrates that proviral DNA into the host chromosome.",
         "reverses the usual flow of genetic information from RNA back to DNA before integrating into the host genome",
         "Lytic bacteriophage cycle", "destroys the host bacterium immediately after assembling new DNA phages",
         "Transformation", "Conjugation"),
        ("pcr", "biotech", 1450, "Polymerase Chain Reaction (PCR)",
         "Forensic scientists amplify a trace DNA sample millions of times by cycling through heat denaturation, primer annealing, and extension with heat-stable Taq polymerase.",
         "exponentially amplifies a specific target DNA region in vitro using temperature cycles and specific primers",
         "Gel electrophoresis", "separates DNA fragments by size through an agarose matrix under an electric field",
         "Bacterial transformation", "DNA sequencing"),
        ("gel-elec", "biotech", 1450, "Gel electrophoresis",
         "Negatively charged DNA fragments migrate toward the positive anode, with shorter fragments traveling farther through the agarose pores than longer fragments.",
         "separates nucleic acid fragments by length based on their uniform negative charge-to-mass ratio",
         "PCR amplification", "copies a target DNA segment exponentially using Taq polymerase",
         "CRISPR editing", "Reverse transcription"),
        ("crispr", "biotech", 1500, "CRISPR-Cas9 genome editing",
         "A programmable guide RNA directs the Cas9 endonuclease to a complementary 20-nucleotide DNA target, introducing a precise double-strand break for gene knockout or repair.",
         "uses an RNA-guided nuclease to make targeted, sequence-specific edits in living genomes",
         "Restriction enzyme digestion", "cuts DNA only at fixed, short palindromic recognition sequences",
         "Gel electrophoresis", "PCR"),
        ("rnai", "regulation", 1550, "Post-transcriptional regulation via miRNA / siRNA",
         "Small noncoding microRNAs base-pair with complementary target mRNAs in the cytoplasm, blocking translation or triggering mRNA degradation.",
         "silences specific genes after transcription by targeting complementary mRNA transcripts",
         "Enhancer-activator binding", "increases transcription initiation rate by looping DNA to the promoter",
         "DNA replication", "Splicing"),
    ]
    qs = tri_pack(6, "bio-u6", items)
    qs.append(q("bio-u6-codon-01", 6, "translation", 1450,
                "A DNA template strand reads `3'-TAC GGA CTT-5'`. What is the corresponding mRNA sequence transcribed from this template?",
                "`5'-AUG CCU GAA-3'`",
                ["`5'-ATG CCT GAA-3'`", "`3'-AUG CCU GAA-5'`", "`5'-UAC GGA CUU-3'`"],
                "RNA polymerase synthesizes mRNA antiparallel (5' to 3') complementary to the 3' to 5' DNA template, pairing A with U."))
    return qs


# ---------------------------------------------------------------------------
# Unit 7: Natural Selection (37)
# ---------------------------------------------------------------------------
def build_unit7() -> list[dict]:
    qs: list[dict] = []
    # 7A. Hardy-Weinberg equilibrium calculations (10)
    hw_cases = [
        (0.04, 1450), (0.09, 1450), (0.16, 1500), (0.25, 1450), (0.36, 1500),
        (0.49, 1550), (0.01, 1550), (0.64, 1550), (0.81, 1600), (0.0025, 1650),
    ]
    for i, (q2, elo) in enumerate(hw_cases, 1):
        q_val = round(q2 ** 0.5, 4)
        p_val = round(1 - q_val, 4)
        het = round(2 * p_val * q_val, 4)
        het_pct = f"{het * 100:.2f}".rstrip("0").rstrip(".") + "%"
        cands = [
            f"{(p_val * q_val) * 100:.2f}".rstrip("0").rstrip(".") + "%",
            f"{(p_val ** 2) * 100:.2f}".rstrip("0").rstrip(".") + "%",
            f"{q_val * 100:.2f}".rstrip("0").rstrip(".") + "%",
            f"{(1 - q2) * 100:.2f}".rstrip("0").rstrip(".") + "%",
            f"{(het / 2) * 100:.2f}".rstrip("0").rstrip(".") + "%",
            "12.5%",
        ]
        dists = []
        for c in cands:
            if c != het_pct and c not in dists:
                dists.append(c)
            if len(dists) == 3:
                break
        prompt = (
            f"In a population in Hardy-Weinberg equilibrium, {q2 * 100:g}% of individuals express a recessive phenotype ($q^2 = {q2}$). "
            f"What percentage of the population are heterozygous carriers ($2pq$)?"
        )
        expl = f"From $q = \\sqrt{{{q2}}} = {q_val:g}$ and $p = 1 - {q_val:g} = {p_val:g}$, the carrier frequency is $2pq = 2({p_val:g})({q_val:g}) = {het:g}$ ({het_pct})."
        qs.append(q(f"bio-u7-hw-{i:02d}", 7, "hardy-weinberg", elo, prompt, het_pct, dists, expl))

    # 7B. 9 core Unit 7 concepts x 3 = 27 (10 + 27 = 37)
    items = [
        ("nat-sel", "evolution", 1400, "Natural selection on existing variation",
         "When antibiotics are applied to a bacterial population, pre-existing resistant mutants survive and reproduce at higher rates, shifting allele frequencies over generations.",
         "increases the frequency of heritable traits that enhance survival and reproduction in a given environment",
         "Lamarckian inheritance", "claims organisms acquire beneficial mutations intentionally in response to need",
         "Genetic drift", "Gene flow"),
        ("bottleneck", "drift", 1450, "Genetic drift (bottleneck effect)",
         "Overhunting reduced northern elephant seals to 20 individuals, leaving today's 100,000 seals with severely depleted genetic diversity regardless of allele fitness.",
         "causes random, non-adaptive shifts in allele frequencies when a population shrinks drastically",
         "Directional selection", "consistently favors one extreme phenotype due to higher reproductive fitness",
         "Gene flow", "Sympatric speciation"),
        ("gene-flow", "evolution", 1450, "Gene flow (migration)",
         "Pollen blown between two neighboring wildflower meadows transfers alleles across populations, keeping their allele frequencies similar.",
         "homogenizes allele frequencies between populations through movement of individuals or gametes",
         "Reproductive isolation", "blocks interbreeding so populations diverge genetically over time",
         "Founder effect", "Stabilizing selection"),
        ("allopatric", "speciation", 1450, "Allopatric speciation",
         "Formation of the Isthmus of Panama split one ancestral snapping shrimp population into Caribbean and Pacific groups that diverged into distinct species.",
         "produces new species when a physical geographic barrier halts gene flow between populations",
         "Sympatric speciation", "forms new species within the same geographic area via polyploidy or habitat differentiation",
         "Convergent evolution", "Stabilizing selection"),
        ("sympatric", "speciation", 1550, "Sympatric speciation via polyploidy",
         "A chromosomal doubling error in a wild wheat plant creates a tetraploid individual that can self-fertilize but cannot produce fertile offspring with diploid neighbors.",
         "establishes instant reproductive isolation without geographic separation",
         "Allopatric speciation", "requires a physical barrier to interrupt gene flow",
         "Gene flow", "Bottleneck effect"),
        ("homol-anal", "phylogeny", 1450, "Convergent evolution (analogous structures)",
         "Dolphins (mammals) and sharks (cartilaginous fish) both evolved streamlined bodies and dorsal fins independently in response to aquatic drag.",
         "produces similar traits independently in unrelated lineages facing similar selective pressures",
         "Homologous structures", "derive from a shared common ancestor even when adapted for different functions",
         "Vestigial structures", "Adaptive radiation"),
        ("parsimony", "phylogeny", 1500, "Maximum parsimony in cladograms",
         "When comparing two competing phylogenetic trees for five vertebrate species, biologists prefer the tree requiring the fewest evolutionary character changes.",
         "selects the phylogenetic hypothesis that explains shared derived characters with the minimum number of evolutionary events",
         "Convergent homoplasy", "assumes the same complex trait evolved independently many times",
         "Hardy-Weinberg equilibrium", "Genetic drift"),
        ("hetero-adv", "selection", 1550, "Heterozygote advantage (balancing selection)",
         "In regions with endemic malaria, sickle-cell heterozygotes ($Hb^A Hb^S$) have higher fitness than either homozygote, maintaining the $Hb^S$ allele in the population.",
         "preserves multiple alleles in a gene pool because heterozygotes outperform both homozygotes",
         "Directional selection", "pushes one allele toward fixation while eliminating the alternative",
         "Genetic drift", "Founder effect"),
        ("pre-post-zyg", "speciation", 1500, "Prezygotic vs postzygotic reproductive barriers",
         "Two closely related firefly species live in the same meadow but never mate because males flash different light patterns (behavioral isolation).",
         "prevents mating or fertilization before a hybrid zygote can ever form",
         "Postzygotic barrier", "reduces hybrid viability or fertility after fertilization has already occurred (such as sterile mules)",
         "Gene flow", "Adaptive radiation"),
    ]
    qs.extend(tri_pack(7, "bio-u7", items))
    return qs


# ---------------------------------------------------------------------------
# Unit 8: Ecology (37)
# ---------------------------------------------------------------------------
def build_unit8() -> list[dict]:
    qs: list[dict] = []
    # 8A. Population growth & 10% trophic energy transfer calculations (10)
    # Logistic growth dN/dt = r_max * N * (K - N) / K (6)
    log_cases = [
        (0.5, 200, 1000, 1500), (0.4, 500, 1000, 1500), (0.2, 800, 1000, 1550),
        (0.5, 400, 2000, 1550), (0.6, 250, 500, 1600), (0.3, 600, 1200, 1600),
    ]
    for i, (r, n_pop, k_cap, elo) in enumerate(log_cases, 1):
        dndt = r * n_pop * (k_cap - n_pop) / k_cap
        ans = f"{dndt:g} individuals/year"
        d1 = f"{r * n_pop:g} individuals/year"
        d2 = f"{r * k_cap:g} individuals/year"
        d3 = f"{(dndt / 2):g} individuals/year"
        prompt = (
            f"A population undergoing logistic growth has $r_{{\\max}} = {r}$ per year, current size $N = {n_pop}$, "
            f"and carrying capacity $K = {k_cap}$. What is the instantaneous population growth rate $dN/dt$?"
        )
        expl = f"Using $dN/dt = r_{{\\max}} N ((K - N)/K) = ({r})({n_pop})(({k_cap} - {n_pop})/{k_cap}) = {dndt:g}$ individuals/year."
        qs.append(q(f"bio-u8-log-{i:02d}", 8, "population-growth", elo, prompt, ans, [d1, d2, d3], expl))

    # Trophic 10% rule calculations (4)
    troph_cases = [
        (100000, 2, "secondary consumers", 1400),
        (500000, 3, "tertiary consumers", 1450),
        (25000, 2, "secondary consumers", 1450),
        (800000, 3, "tertiary consumers", 1500),
    ]
    for i, (prod, steps, target, elo) in enumerate(troph_cases, 1):
        val = prod // (10 ** steps)
        prompt = (
            f"Primary producers in a grassland capture {prod:,} kcal of energy. "
            f"Assuming 10% ecological transfer efficiency per trophic level, how much energy reaches the {target}?"
        )
        expl = f"Applying 10% transfer across {steps} trophic steps gives ${prod:,} \\times (0.1)^{steps} = {val:,}$ kcal."
        qs.append(q(f"bio-u8-troph-{i:02d}", 8, "energy-flow", elo, prompt, f"{val:,} kcal",
                    [f"{val * 10:,} kcal", f"{val // 10:,} kcal", f"{prod // steps:,} kcal"], expl))

    # 8B. 9 core Unit 8 concepts x 3 = 27 (10 + 27 = 37)
    items = [
        ("keystone", "community", 1450, "Keystone species and trophic cascade",
         "Removing sea otters from a kelp forest causes sea urchin populations to explode, devastating kelp beds and collapsing overall biodiversity.",
         "exerts a disproportionately large stabilizing effect on community structure relative to its abundance",
         "Primary producer", "converts sunlight into biomass at the base of the food web",
         "Invasive species", "Detritivore"),
        ("comp-excl", "community", 1450, "Competitive exclusion principle",
         "When two Paramecium species with identical ecological niches are cultured together, one species consistently drives the other to local extinction.",
         "states that two species competing for the exact same limiting resource cannot coexist indefinitely in the same niche",
         "Resource partitioning", "allows similar species to coexist by dividing resources spatially or temporally",
         "Mutualism", "Commensalism"),
        ("dens-dep", "population", 1450, "Density-dependent limiting factors",
         "As a deer herd approaches carrying capacity, disease transmission and competition for winter forage sharply increase mortality.",
         "intensify their effect on birth or death rates as population density rises, regulating populations near K",
         "Density-independent factors", "affect populations regardless of density, such as hurricanes, wildfires, or sudden freezes",
         "Exponential growth", "Primary succession"),
        ("endotherm", "energy", 1450, "Endothermy vs ectothermy",
         "A mouse maintains a constant 37 degrees C body temperature in winter by burning high metabolic energy, whereas a lizard's metabolic rate drops sharply in the cold.",
         "uses internal metabolic heat to regulate body temperature at a high energetic cost",
         "Ectothermy", "relies primarily on external environmental heat, requiring far less food energy per gram",
         "Photosynthesis", "Chemosynthesis"),
        ("invasive", "biodiversity", 1450, "Invasive species disruption",
         "Zebra mussels introduced into the Great Lakes lack native predators and outcompete native mussels while radically altering phytoplankton food webs.",
         "proliferates rapidly in a new habitat free of coevolved predators or parasites, reducing native biodiversity",
         "Keystone predation", "maintains high diversity by keeping dominant competitors in check",
         "Primary succession", "Mutualism"),
        ("eutroph", "human-impact", 1500, "Cultural eutrophication and hypoxic dead zones",
         "Agricultural fertilizer runoff triggers massive algal blooms; when algae die, aerobic bacterial decomposition depletes dissolved oxygen, killing fish.",
         "creates aquatic dead zones through nutrient enrichment followed by microbial oxygen depletion",
         "Biomagnification", "concentrates persistent fat-soluble toxins at higher trophic levels",
         "Carbon sequestration", "Nitrogen fixation"),
        ("biomagnif", "human-impact", 1500, "Biomagnification",
         "Although DDT concentrations in lake water are tiny, top-predator ospreys accumulate lethal tissue concentrations that thin their eggshells.",
         "amplifies persistent, non-biodegradable toxins at each successive step up a food chain",
         "Eutrophication", "depletes dissolved oxygen via excess nutrient runoff and algal decomposition",
         "Trophic cascade", "Resource partitioning"),
        ("prim-succ", "community", 1400, "Primary ecological succession",
         "Following a volcanic eruption that leaves bare basalt rock with no soil, lichens and mosses colonize first, gradually forming soil for grasses and shrubs.",
         "begins on lifeless substrate lacking soil, relying on pioneer species to initiate soil formation",
         "Secondary succession", "rebuilds a community faster after a disturbance such as fire because intact soil and seed banks remain",
         "Climax stability", "Competitive exclusion"),
        ("altruism", "behavior", 1550, "Kin selection and inclusive fitness",
         "A Belding's ground squirrel gives an alarm call that warns closely related sisters of a hawk, increasing its own risk of predation.",
         "evolves when the indirect fitness benefit to genetic relatives outweighs the personal survival cost to the actor",
         "Parasitism", "benefits one species while directly harming an unrelated host",
         "Commensalism", "Taxis"),
    ]
    qs.extend(tri_pack(8, "bio-u8", items))
    return qs


def main() -> None:
    questions = (
        build_unit1() + build_unit2() + build_unit3() + build_unit4()
        + build_unit5() + build_unit6() + build_unit7() + build_unit8()
    )
    validate_batch(questions, expected_count=300, expected_units=8, min_hard=285)
    write_seed_sql(
        OUT,
        "Seed 300 verified, CED-aligned AP Biology questions across all 8 units (mostly hard, Elo 1300-1650).",
        questions,
    )


if __name__ == "__main__":
    main()
