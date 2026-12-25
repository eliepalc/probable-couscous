# Engineering QA/QC Harness Checklist (ALC Rocking Wall Domain Rules)

Before finalizing any engineering memo, calculation workbook, schedule, or drawing review, complete all 5 gates in order. Never skip unit conversions or assume rigid connections without checking movement tolerances.

## Gate 1: Governing Parameters & Units
- Extract and list every given load, geometry, height, and material property **with original units**.
- Convert all units to a single consistent system (e.g., `mm`, `N`, `N/m²`, `N/mm²`) using Python—never estimate mentally.
- Verify that the selected wall/cladding system operates inside its certified envelope:
  - Standard Horizontal Anchor (*Yokokabe Anchor*): positive wind <= **2,000 N/m²**, negative wind <= **1,600 N/m²** (JIS A 5416 compatible ALC panels).
  - Record governing deflection limits: **1/400** (floor slabs), **1/250** (roof slabs, or 1/400 for walkable/heavy-snow roofs), **1/200** (curtain walls).

## Gate 2: Seismic Drift & Movement Compliance
- Confirm whether non-structural walls and cladding attachments are **movable (rocking/sliding)** rather than rigidly fixed.
- Minimum required inter-story drift tracking: **>= 1/150** without detachment or cracks affecting attachment strength (ALC Rocking Wall tests confirm tracking up to **±1/100** with no harmful cracking/detachment).
- Confirm **expansion joints** are specified at structural frame joints, junctions between different systems/heights, corners, and panel horizontal/vertical joints (**10–20 mm** typical width with backup material, bond breaker, and sealant).

## Gate 3: Clearances, Fasteners & Panel Bearing
- Verify minimum clearances between panel back face and structural steel:
  - Standard general detail (100 mm panel): **>= 30 mm** (`>= 45–50 mm` for 150 mm HDR flat panels).
  - Horizontal anchor standard (*Yokokabe*): **>= 70 mm** to columns, **>= 25 mm** to studs.
- Check sub-structure angles & fasteners:
  - Ruler angle (*Jogi Angle*): **L-50×50×6 or larger** (standard), or **L-65×65×6 / L-75×75×6** for heavier HDR panels.
  - Piece angle spacing: **@900 mm or less**.
  - Reinforcement cover: distance from panel surface to reinforcement centroid **>= 12 mm**.
- Verify panel bearing length (roof/floor): **>= 40 mm** and **>= 1/75** of panel length; beam bearing surface width **>= 100 mm**.

## Gate 4: Openings, Cutouts & Reinforcement Integrity
- Confirm **opening reinforcement steel** surrounds all windows/doors so wind loads bypass the ALC panel directly to the main structure.
- Check PUB hardware limits around openings: panel length **<= 1,500 mm** and negative wind pressure **<= 2,000 N/m²**.
- Flag field cutting/drilling/grooving limits:
  - **Drilling:** Max **1 hole** per panel, diameter **<= panel width / 6**, edge **>= 100 mm** from panel attachment point, and **never cut main reinforcing bars**.
  - **Grooving:** Max **1 groove**, width **<= 30 mm**, depth **<= 10 mm**.

## Gate 5: Adjacent Interfaces, Fireproofing & Durability
- Check **mortar/foundation interfaces**: confirm an **insulation/isolation strip** separates the panel base from mortar so mortar does *not* lock rocking movement.
- Confirm **fire-resistant joint filler** (ceramic fiber blanket or rock wool insulation board) is specified where fire resistance/insulation is required.
- Flag incompatible environments (high vibration, continuous high heat/humidity, corrosive gases/chemicals) and ensure heavy objects are supported by the main structure.
- **Final Self-Check:** Prove every `actual <= allowable` inequality with Python output and list missing drawing data as an explicit **RFI / Assumption** rather than guessing.
