# Published download verification

The [v0.8.3 release](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.3) adds eight verified files, bringing the total to 70 files across 11 releases.

On 1 January 2027, all 62 manually uploaded assets across ten releases were downloaded again without a GitHub sign-in. Each file matched the staged release byte for byte. The total was 44,974,990 bytes. GitHub’s generated source tarballs and ZIPs are separate. The [public download log](download-check.txt) records the byte counts.

To check a download, compare the entire SHA-256 value with the output of `Get-FileHash -Algorithm SHA256 -LiteralPath ./filename.zip` in PowerShell, `sha256sum filename.zip` on Linux or `shasum -a 256 filename.zip` on macOS. A checksum is an integrity check. The archives are unsigned.

## [v0.8.3](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.3)

All eight public downloads matched the staged files byte for byte without authentication. Jobs remains at 0.8.2. [Tagged source](https://github.com/gorantlasadwik/NoSpoil/tree/v0.8.3) · [Release notes](release-083.md) · [Caption checks](proofs/caption-box.txt)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-companion-0.8.3.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-companion-0.8.3.zip) | 290,479 | `2c21b7832ca9ba6b39ad0ffe42a00683a6f0b062fcc254653b2b284143526230` |
| [NoSpoil-desktop-0.8.3.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-desktop-0.8.3.zip) | 714,626 | `354ebe4bb9015098ead640725be85277c732f31c26ce8a7fb18861cae31b5d91` |
| [NoSpoil-embed-0.8.3.pyz](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-embed-0.8.3.pyz) | 218,685 | `04f991e0bcbeee193011f391c83a7ac20073b11f1e8787e41d5851ea1d05261d` |
| [NoSpoil-extension-0.8.3.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-extension-0.8.3.zip) | 282,833 | `3c11eecd3cfd73bef5d26d8680252e080bc58cc9bde61a10a3d4fb155038cc39` |
| [NoSpoil-jobs-0.8.2.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-jobs-0.8.2.zip) | 467,369 | `9345b779ed85a7619f44894160b8bc44158ce5c567b3583b0fceb6a2d782cc1a` |
| [NoSpoil-player-0.8.3.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-player-0.8.3.zip) | 258,258 | `ab97f0f2b2dfae611da78a65f29b359c2587e8c1f08ab826f49affbab0a2baaa` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-source-and-evidence.zip) | 6,534,006 | `093e39472b5a59e4d6c05efc282e596a02606c7236c0b6e1d1f0890553d4c413` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/SHA256SUMS.txt) | 648 | `6d8ebf90c7cd29c49bf04c1b99a213d4173dcc45137b2b586906064765891889` |

## [v0.8.2](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.2)

[Source at 76692f5](https://github.com/gorantlasadwik/NoSpoil/tree/76692f593673ad9587644b80c37b6f63661c30de) · [Speech results](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.2/evidence/release-082.json) · [Clean Windows rebuild](rebuild-082.txt)

[Release CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53150350396) passed on [Windows](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53150350396/job/164587905985), [Ubuntu](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53150350396/job/164587905768) and [macOS](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53150350396/job/164587906020). Windows tested native helper installation, rollback and removal with Jobs 0.8.0 and 0.8.1. The desktop, Local and Companion archives match 0.8.1 exactly.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-companion-0.8.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.2/NoSpoil-companion-0.8.1.zip) | 252,726 | `ff927d2c156fc5b923bff08f38eef739369931fc8b9cb82739076575be6b78db` |
| [NoSpoil-desktop-0.8.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.2/NoSpoil-desktop-0.8.1.zip) | 667,517 | `815be654943f19299a84ed2cf54b667a13cde20191cbe8575e819f46c480a666` |
| [NoSpoil-extension-0.8.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.2/NoSpoil-extension-0.8.1.zip) | 248,200 | `9126c636d9e065266828f82e71ae67c511553d89ba180c81c83b1215c14bb7c4` |
| [NoSpoil-jobs-0.8.2.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.2/NoSpoil-jobs-0.8.2.zip) | 467,369 | `9345b779ed85a7619f44894160b8bc44158ce5c567b3583b0fceb6a2d782cc1a` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.2/NoSpoil-source-and-evidence.zip) | 6,125,554 | `b466bedae825e8883a5a8cea5da16c09b3e9243de00dfe6d1416af7c6cad2264` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.2/SHA256SUMS.txt) | 467 | `fbf6fa15e27813464b68c91114f72eff7909f47ea540d941cbb8281e3454f9b3` |

## [v0.8.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.1)

[Source at 41bb2602a4](https://github.com/gorantlasadwik/NoSpoil/tree/41bb2602a46e02c037638d47e85244e029f91d40) · [Package results](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.1/evidence/release-081.json) · [Isolated rebuild](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.1/evidence/rebuild-081.txt) · [Two-hour replay](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.1/evidence/endurance-081.json)

The [release CI run](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53136839083) passed on [Windows](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53136839083/job/164545510110), [Ubuntu](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53136839083/job/164545510292) and [macOS](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53136839083/job/164545510318). The Windows job also checked upgrades from 0.8.0. The Rust CLI and Debian package remain at 0.8.0. Release metadata used the authenticated API. Each download used a separate anonymous HTTPS request.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-companion-0.8.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.1/NoSpoil-companion-0.8.1.zip) | 252,726 | `ff927d2c156fc5b923bff08f38eef739369931fc8b9cb82739076575be6b78db` |
| [NoSpoil-desktop-0.8.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.1/NoSpoil-desktop-0.8.1.zip) | 667,517 | `815be654943f19299a84ed2cf54b667a13cde20191cbe8575e819f46c480a666` |
| [NoSpoil-extension-0.8.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.1/NoSpoil-extension-0.8.1.zip) | 248,200 | `9126c636d9e065266828f82e71ae67c511553d89ba180c81c83b1215c14bb7c4` |
| [NoSpoil-jobs-0.8.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.1/NoSpoil-jobs-0.8.1.zip) | 465,735 | `99bbec47e837acc1da8eaff45e8f6873ab7b443f08fb74924d0b58b537cb77f8` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.1/NoSpoil-source-and-evidence.zip) | 6,059,892 | `754f7acfd5efd218ef8608e47e6333ec9a59064bf27b1e352dbc984ed039aa36` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.1/SHA256SUMS.txt) | 467 | `48387a011a0f19d241f2e8adda828a6d8afed6641499c1c1023ad052eda6e028` |

## [v0.8.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.0)

[Source at bc2f3c4668](https://github.com/gorantlasadwik/NoSpoil/tree/bc2f3c466899ef8afb83096e1d47d8267d111ea8) · [Package record](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/evidence/release-08.json) · [Isolated rebuild](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/evidence/rebuild-08.txt)

The [release commit](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53123359999) passed on [Windows](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53123359999/job/164503405997), [Ubuntu](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53123359999/job/164503405995) and [macOS](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53123359999/job/164503405754). The Windows job also checked upgrades from 0.7.0. The release inventory used the authenticated repository API. Downloads used separate anonymous HTTPS requests.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [nospoil-cli_0.8.0_amd64.deb](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/nospoil-cli_0.8.0_amd64.deb) | 415,716 | `ab37041783957d70143a7507009495f93367acd139bc99fb9dbe67b70b3baac6` |
| [nospoil-cli_0.8.0_amd64.sha256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/nospoil-cli_0.8.0_amd64.sha256) | 95 | `d8e511dcdb3a3c72a4e2c1aad46d3e4e1387886b74913c001ea449ab66e0b7ed` |
| [NoSpoil-companion-0.8.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/NoSpoil-companion-0.8.0.zip) | 249,213 | `4dd91ca974bf9f7544b39002b7b74a791cd350fefbf57a48088ab9624c9a5bc3` |
| [NoSpoil-desktop-0.8.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/NoSpoil-desktop-0.8.0.zip) | 640,541 | `00363a44bfec9f6d1b3995894021cdcccac4d4105cb329ae19864a0739ea4971` |
| [NoSpoil-extension-0.8.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/NoSpoil-extension-0.8.0.zip) | 231,426 | `0306d2b9a9ef9bba4c5a53706c2de6c4501d8b7456079e63aeb824701a9a24e8` |
| [NoSpoil-jobs-0.8.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/NoSpoil-jobs-0.8.0.zip) | 463,354 | `80dcd46cd1a267db2047f124447220fcecef59f9f51b28de043cc3ec069b4d34` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/NoSpoil-source-and-evidence.zip) | 4,605,838 | `dcf222653e1e4e92b401baa10a60be9ff4546dafa03a591bc91af4f7ff209b47` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/SHA256SUMS.txt) | 658 | `8dc770c41405d662959fefad08462cbbf2aba0d36f0b9820b8285c6dc3b8a98d` |

## [v0.7.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.7.0)

[Source at 7652cfd4b1](https://github.com/gorantlasadwik/NoSpoil/tree/7652cfd4b1014afe2e4e836c87a17c9537d9b903) · [Package record](https://github.com/gorantlasadwik/NoSpoil/blob/v0.7.0/evidence/release-07.json) · [Isolated rebuild](https://github.com/gorantlasadwik/NoSpoil/blob/v0.7.0/evidence/rebuild-07.txt)

The [release commit](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53120142919) passed on [Windows](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53120142919/job/164493318532), [Ubuntu](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53120142919/job/164493318523) and [macOS](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53120142919/job/164493318251). The Windows job also checked upgrades from 0.6.0. The local [evidence inventory](EVIDENCE.md) is checked before each job regenerates test data.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [nospoil-cli_0.7.0_amd64.deb](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/nospoil-cli_0.7.0_amd64.deb) | 415,644 | `464070cd85da78665c8680e4ed052f01db8abed007043cc4eb03c377c8d8707b` |
| [nospoil-cli_0.7.0_amd64.sha256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/nospoil-cli_0.7.0_amd64.sha256) | 95 | `2b146709be2f4fe8d2c89486cde4254192277893f4af2f6460be526716ffa74c` |
| [NoSpoil-companion-0.7.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/NoSpoil-companion-0.7.0.zip) | 247,896 | `5db6569ae1959dc73e5de6182300cfef66d1e048d866d9a907dab71196eeca24` |
| [NoSpoil-desktop-0.7.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/NoSpoil-desktop-0.7.0.zip) | 638,720 | `6145f2823848bfd01b1be4e71c61cd16c24cc4abb5a81ef18181fca5589824db` |
| [NoSpoil-extension-0.7.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/NoSpoil-extension-0.7.0.zip) | 230,108 | `3e065eb1c27ba03fb2c3cb67a2c51f608e7ea178c4d6646a8fefa0dbb0b69e0b` |
| [NoSpoil-jobs-0.7.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/NoSpoil-jobs-0.7.0.zip) | 459,293 | `35eab9ab670899a8e76ad445acb8043c4d5db5d76b47ee953a99f75afc4762d1` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/NoSpoil-source-and-evidence.zip) | 3,292,704 | `0d46a9b9c668017c3740f432052b2aabbecc6cbcf998ef64701b9a878031ed26` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/SHA256SUMS.txt) | 658 | `10cc46a4ed447de52a32642b8ca9c3d8c6816bd539e4f591ccf7597a8f64b38f` |

## [v0.6.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.6.0)

The [three-platform CI run](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607) for the 0.6.0 commit passed on [Windows](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607/job/164416835463), [Ubuntu](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607/job/164416835475) and [macOS](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607/job/164416835349). These were engine and packaging checks. See the [workflow](../.github/workflows/check.yml) and [acceptance limits](acceptance.md) for scope.

[Source at bbb0a4c005](https://github.com/gorantlasadwik/NoSpoil/tree/bbb0a4c00525fe03156a605fee25438a24964907) · [Package comparison](https://github.com/gorantlasadwik/NoSpoil/blob/v0.6.0/evidence/public-packages.txt)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [nospoil-cli_0.6.0_amd64.deb](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/nospoil-cli_0.6.0_amd64.deb) | 415,472 | `210182dd2af28c4624f58011d9f6888b751aa058cd70627a772db4fa49c86062` |
| [nospoil-cli_0.6.0_amd64.sha256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/nospoil-cli_0.6.0_amd64.sha256) | 95 | `90ffe663b8bd7d443ba2a857481ca3dea81738dab0429b126c3b5e2459a7757a` |
| [NoSpoil-companion-0.6.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-companion-0.6.0.zip) | 236,178 | `0e58fb763795d7168e7a07216bf3a40b214b9a84259793c6305230feb70282ba` |
| [NoSpoil-desktop-0.6.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-desktop-0.6.0.zip) | 613,442 | `8d78712abf95a778803507691f7e516655732350e537401c54116688b0fab722` |
| [NoSpoil-extension-0.6.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-extension-0.6.0.zip) | 220,565 | `151576eb26a57ace93a607ba22ff5961d6b857149e9a02428e00154d5753bd03` |
| [NoSpoil-jobs-0.6.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-jobs-0.6.0.zip) | 455,266 | `81b7a90a4fc4e056146653d422ee1dcc8939d722e8b7e2b94b5f6cb8a92ba05b` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-source-and-evidence.zip) | 1,888,524 | `84d2dbbbc7b8240d042aee660cd4c274b43bc3d82106543cbddba89ae15c4948` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/SHA256SUMS.txt) | 658 | `7d6987d15b2c4a1256abe5dd8d31625441fc0104532a7b08798748b95a1ae8da` |

## [v0.5.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.5.0)

[Source at 29375255e0](https://github.com/gorantlasadwik/NoSpoil/tree/29375255e0dfb12139256d84d953f5c4340058c2) · [Package comparison](https://github.com/gorantlasadwik/NoSpoil/blob/v0.5.0/evidence/public-packages.txt)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-companion-0.5.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/NoSpoil-companion-0.5.0.zip) | 229,458 | `6d8161ffa7e488b500acb5fc056561a764a1e4edd0853961dacb55fdbf187af2` |
| [NoSpoil-desktop-0.5.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/NoSpoil-desktop-0.5.0.zip) | 606,942 | `18b55787fce0cc0cd356ee473272420b8b295befc7d0982fd5953645be60e604` |
| [NoSpoil-extension-0.5.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/NoSpoil-extension-0.5.0.zip) | 214,065 | `9f117390b47f76f3227d15b263b8012491d57beee3c9c99ef851e7b23c868763` |
| [NoSpoil-jobs-0.5.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/NoSpoil-jobs-0.5.0.zip) | 449,150 | `5bae15ffd1752b24f7f935c7173642ab5eec8bbfb15dfb621ec2d5858cd06735` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/NoSpoil-source-and-evidence.zip) | 1,695,511 | `b80d7ab1b5edec5eb7c9e78487ee482f2a6697eebc67d4474697230f99a639c5` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/SHA256SUMS.txt) | 467 | `0bdc49f803fb8ee7fc408db63f4723e690287afa712da8867e9dafe6f19682e8` |

## [v0.4.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.4.0)

[Source at 178033adca](https://github.com/gorantlasadwik/NoSpoil/tree/178033adca905addf034cfe81dad54493a0f6f86) · [Package comparison](https://github.com/gorantlasadwik/NoSpoil/blob/v0.4.0/evidence/public-packages.txt)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-companion-0.4.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/NoSpoil-companion-0.4.0.zip) | 224,111 | `fa2b20ab1043a609970a9a15c40212a8c326fdfd21482d7e08d2a99c7bcd1d7b` |
| [NoSpoil-desktop-0.4.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/NoSpoil-desktop-0.4.0.zip) | 604,578 | `cb829e4f13c8b57622bb8b3fc5079cdbb4674c7ba687eb007efa6f1a0560559b` |
| [NoSpoil-extension-0.4.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/NoSpoil-extension-0.4.0.zip) | 211,695 | `0496cc342c3a4fa3b483b83b4b73429a330307de712700f845ab748724ff9144` |
| [NoSpoil-jobs-0.4.0.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/NoSpoil-jobs-0.4.0.zip) | 442,542 | `b8e079c227a7f8aed139dda71136ff9cdcaedb890ac392557e2ac5eaa90ab626` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/NoSpoil-source-and-evidence.zip) | 1,647,579 | `75a75e8fddb360805c100c23785fcd6756701f7e842847616568a29d436c13a4` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/SHA256SUMS.txt) | 467 | `2ebf172bebd3d3adb419e94cf16c722f940ceb9de1abc46d23b72cac4a369c5e` |

## [v0.3.0-dev.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.3.0-dev.1)

[Source at f518200501](https://github.com/gorantlasadwik/NoSpoil/tree/f518200501a4f4ca36b41ed2ed3be51daf9fcc8b) · [Package comparison](https://github.com/gorantlasadwik/NoSpoil/blob/v0.3.0-dev.1/evidence/public-packages.txt)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-desktop-0.3.0-dev.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.3.0-dev.1/NoSpoil-desktop-0.3.0-dev.1.zip) | 599,691 | `54e6368ec894b5001d6045edc0c622897caa078b4aa0dbc21116deaf0b6380cf` |
| [NoSpoil-extension-0.3.0-dev.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.3.0-dev.1/NoSpoil-extension-0.3.0-dev.1.zip) | 209,221 | `1c2917badded7a2f3ec5a84357e9ad7331529b828ab89ad1e9a7ca112a7ea4a1` |
| [NoSpoil-jobs-0.3.0-dev.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.3.0-dev.1/NoSpoil-jobs-0.3.0-dev.1.zip) | 423,049 | `58054b28df5bcf5a1db53d65ca3ad5f1a835d15a31f04983cc6365d2700b7f4d` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.3.0-dev.1/NoSpoil-source-and-evidence.zip) | 1,542,106 | `85ccf1ec12d23698e82bef416c1f43c02b24af93d1dadbb3c9bb74aef5f415de` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.3.0-dev.1/SHA256SUMS.txt) | 391 | `c0b2c5843eb78f3b76ad7c786410d6f7a77a46cc254246292c90bad290081325` |

## [v0.2.0-preview.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.2.0-preview.1)

[Source at fe1b428b8a](https://github.com/gorantlasadwik/NoSpoil/tree/fe1b428b8ae40e56e9292064e36eabde09836fa8) · [Package comparison](https://github.com/gorantlasadwik/NoSpoil/blob/v0.2.0-preview.1/evidence/public-packages.txt)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-desktop-0.2.0-preview.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.2.0-preview.1/NoSpoil-desktop-0.2.0-preview.1.zip) | 552,648 | `d25f88abd298d4a3fc62a2b72862fc87309a0f56aed198e6c41234fcf804f99a` |
| [NoSpoil-extension-0.2.0-preview.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.2.0-preview.1/NoSpoil-extension-0.2.0-preview.1.zip) | 188,528 | `e527ab962de5c0ed2b2cec41df84f23eebfed3ebf719124579a183775c19cb66` |
| [NoSpoil-jobs-0.2.0-preview.1.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.2.0-preview.1/NoSpoil-jobs-0.2.0-preview.1.zip) | 392,837 | `bb7102e47cfe803a328d7f06019a1fb3bb2ec92878207a26fe71c6765e3c8d24` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.2.0-preview.1/NoSpoil-source-and-evidence.zip) | 1,468,818 | `7a0f180c7d01f0805e104fa2d65a1ba6172df290e1936e19ac71387de8c77aa6` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.2.0-preview.1/SHA256SUMS.txt) | 403 | `c10450a17bc940a9de2aaad8a6ab9ef57f9c875e255ab16387ac50e57f0f9fc2` |

## [v0.1.0-alpha.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.1.0-alpha.1)

[Source at 141b678c5a](https://github.com/gorantlasadwik/NoSpoil/tree/141b678c5af82bc2de33f337de6a3d410c12ac6d) · [Package comparison](https://github.com/gorantlasadwik/NoSpoil/blob/v0.1.0-alpha.1/evidence/public-packages.txt)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| [NoSpoil-desktop-0.1-alpha.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.1.0-alpha.1/NoSpoil-desktop-0.1-alpha.zip) | 533,475 | `41f1687da84a177b3a777f86c5213ac69c8d5f0f0b2063263d87f2e3a567552e` |
| [NoSpoil-extension-0.1-alpha.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.1.0-alpha.1/NoSpoil-extension-0.1-alpha.zip) | 179,884 | `386bc9f9346500cc2fa49e86840f4f2b3ecac81f31b061a5004ce94702433dba` |
| [NoSpoil-source-and-evidence.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.1.0-alpha.1/NoSpoil-source-and-evidence.zip) | 1,378,553 | `2ea21559ca1854dc9cbc9045bee1d0e2f4a487a935c51cef7194ee1d6f3811d9` |
| [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.1.0-alpha.1/SHA256SUMS.txt) | 292 | `363d07b4f51b4b3996deb267740d85bd3322c482bee6b2d451c6508f1259d9c6` |
