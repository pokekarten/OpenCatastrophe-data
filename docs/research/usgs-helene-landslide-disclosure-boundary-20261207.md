<!--
SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
SPDX-License-Identifier: Apache-2.0
-->

# USGS Helene landslide preview disclosure boundary

The internal Neon sample 147 is a positive occurrence reference, not a
complete detection inventory. Its previous sparse-cell suppression is not
sufficient against subtraction using the known grid and total. Do not export
its spatial grid, suppressed count, cell bounds, impact or source margins.
The new read-only SQL projection permits only source identity and fixed
research flags. It is intentionally more conservative than complementary
suppression: no spatial counts are published at all. The original internal
sample is unchanged and must not be used directly for external release.
Historical disclosures cannot be retracted by this change; no anonymity,
licence, or model-use certification follows. The existing original source
runner remains a research diagnostic, not an external publication interface.
A useful future spatial publication requires separate disclosure review and
a source-authorized release design. No database migration or write is needed.
