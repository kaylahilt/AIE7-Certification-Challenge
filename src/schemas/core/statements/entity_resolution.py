"""
Enhanced Entity Resolution with Temporal Evolution Support

Handles entity lifecycle evolution (SRP-9003 → bidridistrogene_xeboparvovec → Elevidys → ABBV-1234)
"""

from dataclasses import dataclass
from typing import Dict, List, Set, Optional, Any
from datetime import datetime, date
from enum import Enum

class EntityType(str, Enum):
    """
    A *slim-line* ontology for biotech–investment graphs.
    ─────────────────────────────────────────────────────
    • Each value is a single-line string (easy to serialize).
    • We only mint a separate enum member when the subtype
      carries its own verbs or specialised attributes.
    • Everything else is captured by attributes on the node
      (e.g. company_type = 'CRO', modality = 'siRNA').
    """

    # ────────────────  1. ACTORS  ────────────────
    PERSON                    = "person"              # ex: Douglas Ingram (CEO, Sarepta)
    ORG_COMPANY      = "org_company"  # ex: Sarepta, Lonza, Icon
    ORG_REGULATOR    = "org_regulator"  # ex: FDA, EMA
    ORG_PAYOR        = "org_payor"      # ex: CMS, NICE
    ORG_ACADEMIC     = "org_academic"   # ex: Johns Hopkins University
    ORG_DATA_VENDOR  = "org_data_vendor"  # ex: S&P Global, Evaluate
    ORG_PATIENT_ADV  = "org_patient_advocacy"  # ex: MDA, JDRF
    ORG_FINANCIAL    = "org_financial"   # ex: JPMorgan, Jefferies

    # ─────── 2. DRUG ASSETS & TECH  ───────
    DRUG_ASSET         = "drug_asset"   # ex: ELEVIDYS, Imatinib
    DRUG_MODALITY      = "drug_modality"  # ex: gene_editing, ADC, siRNA
    DELIVERY_PLATFORM         = "delivery_platform"   # ex: AAVrh74 capsid, LNP
    TARGET                    = "target"              # ex: PCSK9, DMD gene
    MFG_PROCESS     = "mfg_process"  # ex: adherent perfusion

    # ──────────── 3. MEDICAL CONCEPTS  ────────────
    DISEASE                   = "disease"             # ex: Duchenne Muscular Dystrophy
    ADVERSE_EVENT             = "adverse_event"       # ex: acute liver failure

    # ───────────── 4. EVIDENCE OBJECTS  ───────────
    STUDY                     = "study"               # parent for any study artefact
    ENDPOINT                  = "endpoint"            # ex: 6-minute-walk test
    BIOMARKER                 = "biomarker"           # ex: dystrophin % normal
    REGULATORY_DOCUMENT       = "regulatory_document" # ex: FDA Complete Response Letter

    # ─────────────── 5. EVENT NODES  ──────────────
    EVENT_CLINICAL            = "event_clinical"      # ex: Phase 2 topline read-out
    EVENT_REGULATORY          = "event_regulatory"    # ex: FDA approval 2025-06-24
    EVENT_CORPORATE           = "event_corporate"     # ex: M&A, licensing deal
    EVENT_FINANCIAL           = "event_financial"     # ex: secondary offering, earnings

class EntityEvolutionType(Enum):
    INITIAL = "initial"  # Entity's first appearance in the system
    ALIAS_ADDITION = "alias_addition"  # New nickname added
    NAME_TRANSITION = "name_transition"  # Development → Molecular → Brand
    ACQUISITION = "acquisition"  # SRP-9003 → ABBV-1234
    REBRANDING = "rebranding"  # Company name change

@dataclass
class EntitySnapshot:
    """
    Captures entity state at a specific point in time
    """
    entity_id: str  # Unique, never changes
    primary_name: str  # What it was called at this time
    aliases: Dict[str, float]  # alias -> confidence_score mapping
    valid_from: date
    evolution_type: EntityEvolutionType  # Required - no longer optional
    valid_until: Optional[date] = None  # None = still current
    evolution_reason: str = ""  # "Acquired by Abbvie", "FDA approval brand name", "Initial entity creation"
    
    # Entity attributes at this time point
    attributes: Optional[Dict[str, Any]] = None  # MOA, indication, etc.
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'entity_id': self.entity_id,
            'primary_name': self.primary_name,
            'aliases': self.aliases,
            'valid_from': self.valid_from.isoformat(),
            'valid_until': self.valid_until.isoformat() if self.valid_until else None,
            'evolution_type': self.evolution_type.value if self.evolution_type else None,
            'evolution_reason': self.evolution_reason,
            'attributes': self.attributes or {}
        }

class TemporalEntityResolver:
    """
    Handles entity resolution with temporal evolution support
    
    Key Features:
    1. Tracks entity evolution over time
    2. Resolves historical references correctly
    3. Handles acquisitions and name transitions
    4. Maintains confidence scores for each alias
    """
    
    def __init__(self):
        self.entities: Dict[str, List[EntitySnapshot]] = {}  # entity_id -> [snapshots]
        self.alias_index: Dict[str, str] = {}  # alias -> entity_id
        self.confidence_threshold = 0.8
    
    def add_entity_snapshot(self, snapshot: EntitySnapshot):
        """Add a new snapshot for an entity"""
        if snapshot.entity_id not in self.entities:
            self.entities[snapshot.entity_id] = []
        
        self.entities[snapshot.entity_id].append(snapshot)
        
        # Update alias index
        for alias in snapshot.aliases:
            self.alias_index[alias.lower()] = snapshot.entity_id
        self.alias_index[snapshot.primary_name.lower()] = snapshot.entity_id
    
    def resolve_entity(self, name: str, reference_date: date) -> Optional[EntitySnapshot]:
        """
        Resolve entity name to correct snapshot for given date
        
        Example:
        - resolve_entity("SRP-9003", date(2023, 6, 1)) → Development stage snapshot
        - resolve_entity("SRP-9003", date(2024, 8, 1)) → Could be Elevidys snapshot
        """
        entity_id = self.alias_index.get(name.lower())
        if not entity_id:
            return None
        
        snapshots = self.entities[entity_id]
        
        # Find snapshot valid for the reference date
        for snapshot in sorted(snapshots, key=lambda s: s.valid_from):
            if snapshot.valid_from <= reference_date:
                if snapshot.valid_until is None or reference_date <= snapshot.valid_until:
                    return snapshot
        
        return None
    
    def get_current_entity(self, name: str) -> Optional[EntitySnapshot]:
        """Get current (latest) snapshot for entity"""
        return self.resolve_entity(name, date.today())
    
    def get_entity_timeline(self, entity_id: str) -> List[EntitySnapshot]:
        """Get complete evolution timeline for entity"""
        if entity_id in self.entities:
            return sorted(self.entities[entity_id], key=lambda s: s.valid_from)
        return []
    
    def create_entity_evolution(self, current_entity_id: str, new_primary_name: str,
                              evolution_type: EntityEvolutionType, evolution_date: date,
                              evolution_reason: str, new_aliases: Dict[str, float] = None):
        """
        Create entity evolution event (acquisition, name change, etc.)
        
        Example: SRP-9003 acquired by Abbvie becomes ABBV-1234
        """
        # Close current snapshot
        current_snapshots = self.entities.get(current_entity_id, [])
        if current_snapshots:
            latest = current_snapshots[-1]
            if latest.valid_until is None:
                latest.valid_until = evolution_date
        
        # Create new snapshot
        new_snapshot = EntitySnapshot(
            entity_id=current_entity_id,  # Same entity, different name
            primary_name=new_primary_name,
            aliases=new_aliases or {},
            valid_from=evolution_date,
            evolution_type=evolution_type,
            evolution_reason=evolution_reason
        )
        
        self.add_entity_snapshot(new_snapshot)

# EXAMPLE: Drug Lifecycle Evolution
def setup_srp9003_evolution():
    """Example of how SRP-9003 evolves through development"""
    
    resolver = TemporalEntityResolver()
    
    # Stage 1: Early Development (2020-2022)
    early_dev = EntitySnapshot(
        entity_id="drug_001",
        primary_name="SRP-9003",
        aliases={
            "SRP9003": 0.95,
            "sarepta_gene_therapy": 0.7  # Descriptive, lower confidence
        },
        valid_from=date(2020, 1, 1),
        valid_until=date(2022, 6, 30),
        evolution_type=EntityEvolutionType.INITIAL,
        evolution_reason="Initial entity creation in system",
        attributes={
            "development_stage": "Phase 1/2",
            "indication": "LGMD 2E", 
            "modality": "gene_therapy",
            "mechanism": "dystrophin_replacement"
        }
    )
    
    # Stage 2: Late Development (2022-2024)
    late_dev = EntitySnapshot(
        entity_id="drug_001",
        primary_name="bidridistrogene xeboparvovec",
        aliases={
            "SRP-9003": 0.98,  # Still commonly used
            "bidrid": 0.85,    # Nickname
            "bidridistrogene_xeboparvovec": 0.99
        },
        valid_from=date(2022, 7, 1),
        valid_until=date(2024, 3, 31),
        evolution_type=EntityEvolutionType.NAME_TRANSITION,
        evolution_reason="Molecular name adopted for regulatory filing",
        attributes={
            "development_stage": "Phase 3",
            "indication": "LGMD 2E",
            "modality": "gene_therapy", 
            "mechanism": "dystrophin_replacement"
        }
    )
    
    # Stage 3: Commercial (2024+) - IF this had happened
    # commercial = EntitySnapshot(
    #     entity_id="drug_001",
    #     primary_name="Elevidys-LGMD",  # Hypothetical brand name
    #     aliases={
    #         "SRP-9003": 0.90,  # Historical reference
    #         "bidridistrogene_xeboparvovec": 0.95,
    #         "Elevidys": 0.99
    #     },
    #     valid_from=date(2024, 4, 1),
    #     evolution_type=EntityEvolutionType.NAME_TRANSITION,
    #     evolution_reason="FDA approval with brand name"
    # )
    
    # Hypothetical Stage 4: Acquisition
    acquisition = EntitySnapshot(
        entity_id="drug_001", 
        primary_name="ABBV-1234",
        aliases={
            "SRP-9003": 0.85,  # Historical
            "bidridistrogene_xeboparvovec": 0.90,
            "ABBV1234": 0.95,
            "abbvie_gene_therapy_lgmd": 0.75
        },
        valid_from=date(2024, 6, 1),
        evolution_type=EntityEvolutionType.ACQUISITION,
        evolution_reason="Acquired by AbbVie, renamed under their nomenclature",
        attributes={
            "development_stage": "Phase 3",
            "indication": "LGMD 2E",
            "modality": "gene_therapy",
            "mechanism": "dystrophin_replacement",
            "parent_company": "AbbVie"
        }
    )
    
    resolver.add_entity_snapshot(early_dev)
    resolver.add_entity_snapshot(late_dev)
    resolver.add_entity_snapshot(acquisition)
    
    return resolver

# IMPROVED ENTITY MAPPINGS STRUCTURE
@dataclass
class EntityDefinition:
    """
    Clean structure for entity definitions with proper alias-confidence mapping
    """
    entity_id: str
    entity_type: EntityType
    current_primary_name: str
    aliases: Dict[str, float]  # Direct alias -> confidence mapping
    
    # Separate attributes (not aliases)
    description: Optional[str] = None
    mechanism_of_action: Optional[str] = None
    administration_route: Optional[str] = None
    target_indication: Optional[str] = None
    
    # Canonical flag explanation:
    # True = This is the authoritative/official entity record
    # False = This is a redirect/duplicate that should be merged
    is_canonical: bool = True

# CLEAN ENTITY MAPPINGS
ENTITY_DEFINITIONS = {
    'drug_001': EntityDefinition(
        entity_id='drug_001',
        entity_type=EntityType.DRUG_ASSET,
        current_primary_name='bidridistrogene xeboparvovec',
        aliases={
            'SRP-9003': 0.98,
            'bidrid': 0.85,
            'bidridistrogene_xeboparvovec': 0.99
        },
        description='Gene therapy for limb-girdle muscular dystrophy type 2E',
        mechanism_of_action='dystrophin_replacement',
        administration_route='intravenous_infusion',
        target_indication='LGMD_2E',
        is_canonical=True
    ),
    
    'drug_002': EntityDefinition(
        entity_id='drug_002', 
        entity_type=EntityType.DRUG_ASSET,
        current_primary_name='delandistrogene moxeparvovec',
        aliases={
            'ELEVIDYS': 0.99,
            'SRP-9001': 0.95,
            'Elevidys': 0.99
        },
        description='Gene therapy for Duchenne muscular dystrophy',
        mechanism_of_action='micro_dystrophin_delivery',
        administration_route='intravenous_infusion', 
        target_indication='Duchenne_MD',
        is_canonical=True
    ),
    
    'indication_001': EntityDefinition(
        entity_id='indication_001',
        entity_type=EntityType.DISEASE,
        current_primary_name='limb_girdle_muscular_dystrophy_type_2e',
        aliases={
            'LGMD 2E': 0.99,
            'LGMD2E': 0.95,
            'beta-sarcoglycanopathy': 0.85,
            'LGMD type 2E': 0.98
        },
        description='Autosomal recessive muscular dystrophy caused by mutations in SGCB gene',
        is_canonical=True
    ),
    
    'clinical_trial_001': EntityDefinition(
        entity_id='clinical_trial_001',
        entity_type=EntityType.STUDY,
        current_primary_name='SRP-9003_Phase3_LGMD2E_STARDUST',
        aliases={
            'STARDUST study': 0.95,
            'NCT12345678': 0.99,  # Hypothetical NCT number
            'SRP-9003 Phase 3': 0.90,
            'STARDUST': 0.88
        },
        description='Phase 3 study of bidridistrogene xeboparvovec in LGMD 2E patients',
        is_canonical=True
    ),
    
    'person_001': EntityDefinition(
        entity_id='person_001',
        entity_type=EntityType.PERSON,
        current_primary_name='Douglas_S_Ingram',
        aliases={
            'Doug Ingram': 0.99,
            'Douglas Ingram': 0.95,
            'Douglas S. Ingram': 0.99,
            'Mr. Ingram': 0.85
        },
        description='Chief Executive Officer & Director, Sarepta Therapeutics',
        is_canonical=True
    ),
    
    'person_002': EntityDefinition(
        entity_id='person_002',
        entity_type=EntityType.PERSON,
        current_primary_name='Louise_R_Rodino_Klapac',
        aliases={
            'Dr. Louise R. Rodino-Klapac': 0.99,
            'Louise Rodino-Klapac': 0.95,
            'Dr. Rodino-Klapac': 0.90
        },
        description='President, Research & Development and Technical Operations, Sarepta Therapeutics',
        is_canonical=True
    ),
    
    # Comprehensive Drug/Therapeutic Entities from SRPT Document
    'drug_003': EntityDefinition(
        entity_id='drug_003',
        entity_type=EntityType.DRUG_ASSET,
        current_primary_name='SRP-9004',
        aliases={
            'SRP-9004': 0.99
        },
        description='AAV gene therapy for LGMD Type 2D (discontinued after fatal SAE)',
        mechanism_of_action='gene_therapy',
        administration_route='intravenous_infusion',
        target_indication='LGMD_2D',
        is_canonical=True
    ),
    
    'drug_004': EntityDefinition(
        entity_id='drug_004',
        entity_type=EntityType.DRUG_ASSET,  # Small molecules are still drug assets
        current_primary_name='sirolimus',
        aliases={
            'Sirolimus': 0.99,
            'rapamycin': 0.85,
            'mTOR inhibitor': 0.70
        },
        description='mTOR-inhibitor immunosuppressant being tested as prophylactic therapy',
        mechanism_of_action='mTOR_inhibition',
        administration_route='oral',
        target_indication='liver_injury_prophylaxis',
        is_canonical=True
    ),
    
    'platform_001': EntityDefinition(
        entity_id='platform_001',
        entity_type=EntityType.DRUG_MODALITY,
        current_primary_name='siRNA_platform',
        aliases={
            'siRNA platform': 0.99,
            'RNA interference platform': 0.90,
            'RNAi pipeline': 0.85
        },
        description="Sarepta's RNA-interference pipeline, prioritized over additional AAV programs",
        is_canonical=True
    ),
    
    'delivery_001': EntityDefinition(
        entity_id='delivery_001',
        entity_type=EntityType.DELIVERY_PLATFORM,
        current_primary_name='AAV_vector',
        aliases={
            'AAV vector': 0.99,
            'Adeno-Associated Virus vector': 0.95,
            'AAV': 0.90
        },
        description='Viral vector used across systemic gene therapies with class-wide rare risk of liver injury',
        is_canonical=True
    ),
    
    'manufacturing_001': EntityDefinition(
        entity_id='manufacturing_001',
        entity_type=EntityType.MFG_PROCESS,
        current_primary_name='adherent_manufacturing',
        aliases={
            'adherent manufacturing': 0.99,
            'Process B': 0.95,
            'adherent process': 0.90
        },
        description='Manufacturing process used by ELEVIDYS and SRP-9003',
        is_canonical=True
    ),
    
    'manufacturing_002': EntityDefinition(
        entity_id='manufacturing_002',
        entity_type=EntityType.MFG_PROCESS,
        current_primary_name='suspension_manufacturing',
        aliases={
            'suspension manufacturing': 0.99,
            'suspension process': 0.95
        },
        description='Manufacturing process used by SRP-9004',
        is_canonical=True
    ),
    
    # Disease/Indication Entities
    'indication_002': EntityDefinition(
        entity_id='indication_002',
        entity_type=EntityType.DISEASE,
        current_primary_name='LGMD_2D',
        aliases={
            'LGMD 2D': 0.99,
            'Limb-Girdle Muscular Dystrophy Type 2D': 0.95,
            'LGMD2D': 0.90
        },
        description='Rare neuromuscular disease, target of SRP-9004',
        is_canonical=True
    ),
    
    'indication_003': EntityDefinition(
        entity_id='indication_003',
        entity_type=EntityType.DISEASE,
        current_primary_name='DMD',
        aliases={
            'DMD': 0.99,
            'Duchenne Muscular Dystrophy': 0.95,
            'Duchenne': 0.90
        },
        description='Genetic muscle-wasting disease, indication for ELEVIDYS',
        is_canonical=True
    ),
    
    # Adverse Events
    'adverse_event_001': EntityDefinition(
        entity_id='adverse_event_001',
        entity_type=EntityType.ADVERSE_EVENT,
        current_primary_name='acute_liver_injury',
        aliases={
            'ALI': 0.99,
            'Acute Liver Injury': 0.95,
            'elevated liver enzymes': 0.80
        },
        description='Elevated liver enzymes that can rarely progress to ALF after systemic AAV gene-therapy',
        is_canonical=True
    ),
    
    'adverse_event_002': EntityDefinition(
        entity_id='adverse_event_002',
        entity_type=EntityType.ADVERSE_EVENT,
        current_primary_name='acute_liver_failure',
        aliases={
            'ALF': 0.99,
            'Acute Liver Failure': 0.95
        },
        description='Rare, potentially fatal progression of ALI; class risk for AAV therapies',
        is_canonical=True
    ),
    
    # Organizations
    'company_001': EntityDefinition(
        entity_id='company_001',
        entity_type=EntityType.ORG_COMPANY,
        current_primary_name='Sarepta_Therapeutics',
        aliases={
            'Sarepta': 0.95,
            'Sarepta Therapeutics': 0.99,
            'Sarepta Therapeutics, Inc.': 0.99,
            'SRPT': 0.90
        },
        description='Public biopharmaceutical company developing gene-therapy & RNA-based treatments',
        is_canonical=True
    ),
    
    'regulatory_001': EntityDefinition(
        entity_id='regulatory_001',
        entity_type=EntityType.ORG_REGULATOR,
        current_primary_name='FDA',
        aliases={
            'FDA': 0.99,
            'U.S. Food & Drug Administration': 0.95,
            'Food and Drug Administration': 0.90
        },
        description='Government regulator overseeing safety/labeling of therapeutics',
        is_canonical=True
    ),

    'info_provider_001': EntityDefinition(
        entity_id='info_provider_001',
        entity_type=EntityType.ORG_DATA_VENDOR,
        current_primary_name='SP_Global_Market_Intelligence',
        aliases={
            'S&P Global Market Intelligence': 0.99,
            'S&P Global': 0.90
        },
        description='Financial-information provider that produced the edited transcript',
        is_canonical=True
    )
}

class EntityValidator:
    """
    Validates entity references and entity types, triggers HITL for unknown entities and unauthorized types
    Enforces whitelist approach - new EntityType values require HITL approval
    """
    
    def __init__(self, entity_definitions: Dict[str, EntityDefinition]):
        self.known_entities = entity_definitions
        self.alias_to_entity = self._build_alias_index()
    
    def _build_alias_index(self) -> Dict[str, str]:
        """Build index from all aliases to entity IDs"""
        index = {}
        for entity_id, definition in self.known_entities.items():
            # Add primary name
            index[definition.current_primary_name.lower()] = entity_id
            
            # Add all aliases
            for alias in definition.aliases:
                index[alias.lower()] = entity_id
        
        return index
    
    def validate_entity_reference(self, entity_name: str, confidence: float) -> Dict[str, Any]:
        """
        Validate if entity reference is known, return resolution result
        """
        entity_id = self.alias_to_entity.get(entity_name.lower())
        
        if entity_id:
            entity_def = self.known_entities[entity_id]
            return {
                'status': 'resolved',
                'entity_id': entity_id,
                'primary_name': entity_def.current_primary_name,
                'confidence': confidence,
                'needs_hitl': False
            }
        else:
            return {
                'status': 'unknown_entity',
                'entity_name': entity_name,
                'confidence': confidence,
                'needs_hitl': True,
                'hitl_reason': 'Entity not found in knowledge base'
            }
    
    def validate_entity_type(self, entity_type_str: str) -> Dict[str, Any]:
        """
        Validate if entity type is in approved whitelist
        Enforces HITL for new entity types not in EntityType enum
        """
        try:
            # Check if entity type is in our approved enum
            EntityType(entity_type_str)
            return {
                'status': 'approved_type',
                'entity_type': entity_type_str,
                'needs_hitl': False
            }
        except ValueError:
            return {
                'status': 'unauthorized_entity_type', 
                'entity_type': entity_type_str,
                'needs_hitl': True,
                'hitl_reason': f'Entity type "{entity_type_str}" not in approved EntityType whitelist. Requires HITL approval to add new type.'
            }
    
    def validate_entity_with_type(self, entity_name: str, entity_type_str: str, confidence: float) -> Dict[str, Any]:
        """
        Combined validation for both entity reference and entity type
        """
        # First validate the entity type
        type_validation = self.validate_entity_type(entity_type_str)
        if type_validation['needs_hitl']:
            return type_validation
        
        # Then validate the entity reference
        entity_validation = self.validate_entity_reference(entity_name, confidence)
        if entity_validation['needs_hitl']:
            entity_validation['entity_type'] = entity_type_str
        
        return entity_validation

# EXAMPLE USAGE
def test_temporal_resolution():
    """Test temporal entity resolution"""
    resolver = setup_srp9003_evolution()
    
    # Historical reference from 2021
    entity_2021 = resolver.resolve_entity("SRP-9003", date(2021, 6, 1))
    print(f"2021: {entity_2021.primary_name}")  # Should be "SRP-9003"
    
    # Reference from 2023
    entity_2023 = resolver.resolve_entity("SRP-9003", date(2023, 6, 1))  
    print(f"2023: {entity_2023.primary_name}")  # Should be "bidridistrogene xeboparvovec"
    
    # Reference after acquisition
    entity_2024 = resolver.resolve_entity("SRP-9003", date(2024, 8, 1))
    print(f"2024: {entity_2024.primary_name}")  # Should be "ABBV-1234"
    
    # Timeline view
    timeline = resolver.get_entity_timeline("drug_001")
    for snapshot in timeline:
        print(f"{snapshot.valid_from}: {snapshot.primary_name} ({snapshot.evolution_reason})")

if __name__ == "__main__":
    test_temporal_resolution()