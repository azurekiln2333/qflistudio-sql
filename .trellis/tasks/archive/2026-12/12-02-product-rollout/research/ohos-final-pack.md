# OHOS final packing repair

## Observed failure

PR run 47195766139 attempt 1, API head
3f39f4a158f85eaf473f7b8258314127305403b0, built merge
edb83095f5c551d7f3eb86973c6637f1a0d6a7bb, failed OHOS job 144649625990.
The other seven application rows succeeded. Cloud 47195766293 and native
47195766121 succeeded. This is historical evidence, not final-pack acceptance.

At 2026-12-03T22:33:11Z the mismatch diagnostic compared 126 HAP members:
one payload change (pack.info, 569 to 823 bytes), 125 metadata-only changes,
no additions or removals. Standalone HAP: 196625314 bytes,
SHA256 aee725aa781e7915fd6b39510164d9506c6a2adee4f7781dc888414b863c5608.
Embedded HAP: 196625568 bytes,
SHA256 811695f316031b0477b9c02902a0f406560dbeb9815b6ed2afe42d5dc7652861.
Inspection and finalization rejected the mismatch; no OHOS package was uploaded.

## Repair contract and review

Keep Flutter build app / Hvigor assembleApp. Its generated root metadata must
equal the standalone HAP metadata as a complete, type-sensitive parsed object.
Bind bundle, effective pubspec version and one-entry topology to source. Use
the official toolchain app_packing_tool.jar with --replace-pack-info false
in a fresh private working directory. Freeze all input hashes before final
packing. Verify staged inputs, original files, tools and final APP members
before replacing the APP. All existing inspectors and package receipts remain.

The locked Flutter revision 62357a93d653bf844f730bb1f4b7cc9e2139d14e
uses pubspec 1.0.0+1 through local.properties and the TS Hvigor app-context
setter. Effective OHOS code is numeric 1, name is 1.0.0. AppScope's 1000000
does not take precedence. API encodings are preserved by complete metadata
equality; no compiled minAPIVersion/targetAPIVersion numerical identity is
asserted. Installed generators transform those separately.

Independent source review passed corrected helper SHA256
fd1674bc2e726fd40938c0dee50a616368d3d7e6a8ccd1e4ea50e2ed65603b5c
and hosted test SHA256
fd9025d9951ae1b85b53664e55e36bd85ab6134db41df00fa69803334bb3b308.
P5 also verified the command/path spelling against cached official packer
source and installed Hvigor 6.26.4. Those checks do not establish runner
execution. New cloud contracts and an actual HAP/APP job remain required.

## iOS application checkpoint

PR iOS job 144649626033 succeeded against the built merge above, with core
8e031313ffc8d531c5a6b4d131f721f35da04c86. Its receipt records
packages/QFLISQLab-1.0.0-ios-arm64-unsigned.xcarchive.zip, 54518230 bytes,
SHA256 74fc045c2ae3f82b231e4e37bfaec604db4236618a1b9775b576c49a74b9ba3f.
Artifact app-ios-arm64 ID 15783564353 has archive digest
sha256:16db9c2c0a9a9c9adba07513cd9f9afff5c9a3fdf74090e06466585f81271e12,
created 2026-12-03T23:31:37Z, expires 2026-12-17T23:31:34Z. The archive
digest and package digest are distinct.

Targeted iOS run 47219046721 attempt 1 also succeeded. Job 144665699486
binds its checkout and receipt directly to 3f39f4a158f85eaf473f7b8258314127305403b0,
with the same core pin. Its package has 54518236 bytes and SHA256
c82e6231484eac873c4f78a696fd8492722c903715ee5c416697fe77d1a0e8b1.
Neither unsigned archive establishes signing or device installation acceptance.
