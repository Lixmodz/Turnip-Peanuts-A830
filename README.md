# Turnip Peanuts A830 (experimental)

Experimental Mesa Turnip Vulkan builds targeting Qualcomm Adreno 830 / Snapdragon 8 Elite.

## Build workflows

### 1. Gen8 / Peanuts Native legacy baseline
1. Open the repository's **Actions** tab.
2. Select **Build Adreno 830**.
3. Choose **Run workflow** on the `main` branch.
4. Download the artifact named `Turnip-Peanuts-A830-experimental`.

This recipe builds the pinned Alliance-Sky Peanuts Native Gen8 source and applies its A8xx patch series.

### 2. Mesa main / A830 tuned (new experimental track)
1. Open **Actions**.
2. Select **Build Adreno 830 - Mesa Main (experimental)**.
3. Choose **Run workflow**.
4. Download `Turnip-Peanuts-A830-MesaMain-experimental` after the job succeeds.

This track pins the Mesa commit and Banners-Turnip recipe, applies the A830 prefetch adjustment, repackages the library for Peanuts Native, and validates the ZIP and ELF before uploading it.

## Important

- A successful CI build proves that the source compiled and passed packaging checks. It does not prove that the driver loads or renders correctly on a POCO F7 Ultra.
- Keep the previous working driver available before testing.
- Do not replace Android system graphics libraries.
- Do not assume that the tuned variant is faster; compare the same game, scene, settings, and thermal conditions.
- The new Mesa-main track is experimental and has not yet been run from this repository.

## Sources and reproducibility

- Legacy recipe: Alliance-Sky/turnip-peanuts-native at `e910f20c4672c36088ff95eb337cc2586787b263`.
- Mesa-main recipe: The412Banner/Banners-Turnip at `38d653191c3780d784893e1123ff22e945a58e59`.
- Mesa source commit: `fe24cbaefe403aad62f8f4705612a68cbf68cc9a`.
- Research notes: [docs/A830-RESEARCH.md](docs/A830-RESEARCH.md).

Review upstream licenses and notices before redistribution.
