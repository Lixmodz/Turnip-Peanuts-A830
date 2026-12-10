# Turnip Peanuts A830 (experimental)

Experimental build workflow for a Mesa Turnip Vulkan driver targeting Qualcomm Adreno 830 / Snapdragon 8 Elite.

## Build

1. Open the repository's **Actions** tab.
2. Select **Build Adreno 830**.
3. Choose **Run workflow** on the `main` branch.
4. Wait for the job to finish.
5. If successful, download the artifact named `Turnip-Peanuts-A830-experimental`.

The artifact is intended for testing in compatible Android Vulkan driver managers. A successful CI build does not guarantee compatibility, stability, or better performance on every game or device.

## Source and reproducibility

The workflow checks out Alliance-Sky/turnip-peanuts-native at the pinned commit:

`e910f20c4672c36088ff95eb337cc2586787b263`

Review upstream source, licenses, and notices before redistribution.

## Safety and testing

- This is experimental software; use at your own risk.
- Keep a known-working driver package available before testing.
- Do not replace Android system graphics libraries.
- Test Vulkan initialization and several applications before relying on it.
- Report rendering corruption, crashes, device model, Android version, and game/app details.

## Status

The repository contains a build workflow only. No compiled driver is included until a successful GitHub Actions run produces the artifact.
