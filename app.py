import asyncio
import logging
import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import IntEnum, auto
from typing import Final, Annotated, TypeAlias, Protocol, Optional

# --- ABSTRACTIONS ET TYPES STRICTS ---
Level: TypeAlias = Annotated[float, "Valeur normalisée [0.0, 1.0]"]
Power: TypeAlias = Annotated[float, "Multiplicateur de croissance >= 1.0"]

class MentalState(IntEnum):
    CRISIS = auto()      # Cortisol saturé (Survie)
    STABILIZING = auto() # Récupération active
    OPTIMAL = auto()     # État de Flow (Équilibre)
    EVOLVING = auto()    # Antifragilité (Expansion)

@dataclass(frozen=True, slots=True)
class BioMetrics:
    """Instantané immuable haute fidélité."""
    state: str
    serotonin: Level
    cortisol: Level
    neuroplasticity: Power
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

# --- MOTEUR DE HAUTE PRÉCISION (HORMÈSE) ---

class Engine(Protocol):
    def calculate_delta(self, impact: float, cortisol: Level, plasticity: Power) -> tuple[float, float, float]: ...

class ResilienceEngine:
    """Calcule la réponse bio-informatique selon la loi de l'hormèse."""
    
    def calculate_delta(self, impact: float, cortisol: Level, plasticity: Power) -> tuple[float, float, float]:
        if abs(impact) < 1e-5: return 0.0, 0.0, 0.0

        if impact < 0: # CHALLENGE / STRESS
            # Absorption logarithmique du stress basée sur la plasticité actuelle
            absorption = math.log1p(max(1.0, plasticity))
            delta_cortisol = abs(impact) / (absorption * 2.5)
            
            # Croissance : Utilise une courbe cosinus pour simuler l'efficacité
            # L'efficacité chute drastiquement si le cortisol approche 1.0 (seuil toxique)
            efficiency = math.cos(cortisol * (math.pi / 2))
            delta_plasticity = abs(impact) * 0.2 * max(0.0, efficiency)
            
            return delta_cortisol, -(delta_cortisol * 0.4), delta_plasticity

        # RÉCUPÉRATION / SUCCÈS
        return -(cortisol * 0.6), impact * 0.45, 0.05

# --- LE NOYAU SOUVERAIN (SYSTÈME 10/10) ---

class SovereignMentalCore:
    """Système de gestion cognitive à haute résilience et thread-safe."""

    def __init__(self, user_id: str, engine: Optional[Engine] = None):
        self._user_id: Final = user_id
        self._engine: Final = engine or ResilienceEngine()
        
        # État Interne (Privé et protégé par Lock)
        self._serotonin: Level = 0.80
        self._cortisol: Level = 0.10
        self._plasticity: Power = 1.0
        self._state = MentalState.OPTIMAL
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(f"Core.{user_id}")

    def _clamp(self, value: float, low: float = 0.0, high: float = 1.0) -> float:
        return max(low, min(high, value))

    @property
    def metrics(self) -> BioMetrics:
        """Retourne une vue immuable des constantes."""
        return BioMetrics(
            state=self._state.name,
            serotonin=round(self._serotonin, 4),
            cortisol=round(self._cortisol, 4),
            neuroplasticity=round(self._plasticity, 4)
        )

    def _update_state(self) -> None:
        """Détermination de l'état par logique floue simplifiée."""
        if self._cortisol > 0.75: self._state = MentalState.CRISIS
        elif self._serotonin > 0.82 and self._cortisol < 0.25: self._state = MentalState.EVOLVING
        elif self._serotonin > 0.55: self._state = MentalState.OPTIMAL
        else: self._state = MentalState.STABILIZING

    async def process_event(self, label: str, intensity: float) -> None:
        """Traitement atomique d'un stimulus."""
        async with self._lock:
            dc, ds, dp = self._engine.calculate_delta(intensity, self._cortisol, self._plasticity)
            
            self._cortisol = self._clamp(self._cortisol + dc)
            self._serotonin = self._clamp(self._serotonin + ds)
            self._plasticity = max(1.0, self._plasticity + dp)
            
            self._update_state()
            self._logger.info(f"[{label}] -> State: {self._state.name} (P: {self._plasticity:.2f})")

    async def run_circadian_cycle(self) -> None:
        """Maintenance passive : simule le repos et l'homéostasie."""
        async with self._lock:
            self._cortisol *= 0.85 # Élimination rapide du cortisol au repos
            self._serotonin = self._clamp(self._serotonin + 0.05)
            self._update_state()

# --- INITIALISATION ET REBOOT ---

async def main():
    print("--- STARTING SOVEREIGN CORE [VERSION 10/10] ---")
    core = SovereignMentalCore("KILIANDIAMA")

    # Scénario : Session de travail intense puis Deep Rest
    events = [
        ("Complexity Challenge", -0.85),
        ("Creative Breakthrough", 0.90),
        ("Environmental Stress", -0.40)
    ]

    for label, intensity in events:
        await core.process_event(label, intensity)

    # Simulation d'un cycle de repos
    await core.run_circadian_cycle()

    m = core.metrics
    print(f"\n[STATUS FINAL]")
    print(f"ÉTAT      : {m.state}")
    print(f"PLASTICITÉ: {m.neuroplasticity}")
    print(f"CORTISOL  : {m.cortisol}")
    print(f"SÉROTONINE: {m.serotonin}")
    print("\n--- REBOOT SUCCESSFUL : SYSTEM ASCENDED ---")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    asyncio.run(main())
