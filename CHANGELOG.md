# CHANGELOG

<!-- version list -->

## v8.17.2 (2026-12-14)

### Bug Fixes

- **evaluators**: SAO-21724 remove legacy protect fallback path in runtime
  ([#315](https://github.com/agentcontrol/agent-control/pull/315),
  [`e2f5685`](https://github.com/agentcontrol/agent-control/commit/e2f5685746bdac0ffa716cf6b7407e26daab6ff4))

### Chores

- **release**: Ts sdk v3.6.1 [skip ci]
  ([`ddb5c65`](https://github.com/agentcontrol/agent-control/commit/ddb5c65538088e31435756b04cd789a87d121923))

- **release**: Ts sdk v3.6.2 [skip ci]
  ([`b5f9533`](https://github.com/agentcontrol/agent-control/commit/b5f953303d85b63c91b872386cf9c0c918e9385e))


## v8.17.1 (2026-12-10)

### Bug Fixes

- **evaluators**: Sao 21954 block external json schema references
  ([#313](https://github.com/agentcontrol/agent-control/pull/313),
  [`86e62bc`](https://github.com/agentcontrol/agent-control/commit/86e62bcb074d0acc2a33c485cfb8267c02110913))

- **server**: Validate control-binding targets and runtime token exchange locally
  [SAO-21395][SAO-21452] ([#308](https://github.com/agentcontrol/agent-control/pull/308),
  [`5da8ef1`](https://github.com/agentcontrol/agent-control/commit/5da8ef114a8d46037fad038d0fd1d02a8985ec2a))


## v8.17.0 (2026-11-20)

### Chores

- **release**: Ts sdk v3.6.0 [skip ci]
  ([`d3c723c`](https://github.com/agentcontrol/agent-control/commit/d3c723c79df51bd27bb7e86e4190af6997824c20))

### Features

- **evaluators**: Revert update runtime urls (#298)
  ([#306](https://github.com/agentcontrol/agent-control/pull/306),
  [`d82f503`](https://github.com/agentcontrol/agent-control/commit/d82f503fce6d5020db47ff1c1ddafe12c26bb9f1))


## v8.16.0 (2026-11-20)

### Bug Fixes

- **evaluators**: Use galileo-core Span alias for child spans
  ([#303](https://github.com/agentcontrol/agent-control/pull/303),
  [`a77589b`](https://github.com/agentcontrol/agent-control/commit/a77589bfcbecf31e59aa0a8ab970c4ea9c442fad))

- **server**: Validate Orbit binding-list targets locally
  ([#297](https://github.com/agentcontrol/agent-control/pull/297),
  [`39140e0`](https://github.com/agentcontrol/agent-control/commit/39140e028b5b636fe35654dfd71ef14edec08088))

- **server**: Validate targets before binding authorization [SAO-20817]
  ([#305](https://github.com/agentcontrol/agent-control/pull/305),
  [`ece2edb`](https://github.com/agentcontrol/agent-control/commit/ece2edb87bbb2dc84c1902c1a2ff476da150717b))

### Chores

- **release**: Ts sdk v3.5.0 [skip ci]
  ([`b1cfa88`](https://github.com/agentcontrol/agent-control/commit/b1cfa88974e5939c4705bc2818d1d3ff6c2b823d))

### Features

- **evaluators**: Update runtime urls
  ([#298](https://github.com/agentcontrol/agent-control/pull/298),
  [`7027bbb`](https://github.com/agentcontrol/agent-control/commit/7027bbbb985b2e8e4d912f6d9e40c74e1bc19f1c))


## v8.15.0 (2026-10-23)

### Chores

- **release**: Ts sdk v3.4.0 [skip ci]
  ([`4b8b345`](https://github.com/agentcontrol/agent-control/commit/4b8b3454d42f1faa9ca9dcbedd2f03fa6ce5e989))

### Features

- **evaluators**: Add Galileo Decision Models evaluator
  ([#293](https://github.com/agentcontrol/agent-control/pull/293),
  [`c7cd862`](https://github.com/agentcontrol/agent-control/commit/c7cd86217332f92abfaa80b934a650e9bc8894f5))


## v8.14.0 (2026-10-19)

### Features

- **evaluators**: Add evaluator for LLM
  ([#290](https://github.com/agentcontrol/agent-control/pull/290),
  [`607a91d`](https://github.com/agentcontrol/agent-control/commit/607a91da0cd7fb98ab1f42ede9410f0565591066))


## v8.13.0 (2026-10-13)

### Features

- **evaluators**: Put runtime records behind a flag
  ([#288](https://github.com/agentcontrol/agent-control/pull/288),
  [`59b2ec5`](https://github.com/agentcontrol/agent-control/commit/59b2ec5fa7f27d1951bf2af8b73cc3f2d543b0f5))

- **sdk**: Add StepRecorder for incremental trace/session Step trees
  ([#287](https://github.com/agentcontrol/agent-control/pull/287),
  [`4f342ed`](https://github.com/agentcontrol/agent-control/commit/4f342edc2f58900b977a5a88d009c4e457e26055))


## v8.12.0 (2026-10-09)

### Features

- **engine**: Capture per-control execution duration [SAO-18023]
  ([#283](https://github.com/agentcontrol/agent-control/pull/283),
  [`d1b9d21`](https://github.com/agentcontrol/agent-control/commit/d1b9d21f900129a33661f0f1449f989166da27ce))

- **evaluators**: 17516 request payload contract
  ([#271](https://github.com/agentcontrol/agent-control/pull/271),
  [`1f07d7c`](https://github.com/agentcontrol/agent-control/commit/1f07d7cee069c5515c384d2fa794dfbaa8fcdce0))

- **examples**: Add TypeSafe Jev evaluator example
  ([#279](https://github.com/agentcontrol/agent-control/pull/279),
  [`095edf0`](https://github.com/agentcontrol/agent-control/commit/095edf0321e7c2ed46f16cffcfb66bfcbd79f2ed))

- **sdk**: Add Step.children ([#282](https://github.com/agentcontrol/agent-control/pull/282),
  [`86fbbfe`](https://github.com/agentcontrol/agent-control/commit/86fbbfe42bf95a332c100fa29e3d7056ea7f9ad4))

- **server**: Report sanitized diagnostics on upstream 4xx rejections [SAO-17523]
  ([#270](https://github.com/agentcontrol/agent-control/pull/270),
  [`db9c667`](https://github.com/agentcontrol/agent-control/commit/db9c6676f058d91b08f761626cdad5113696df92))


## v8.11.0 (2026-10-02)

### Features

- **evaluators**: Send authenticated execution context to runners api
  ([#278](https://github.com/agentcontrol/agent-control/pull/278),
  [`60814a8`](https://github.com/agentcontrol/agent-control/commit/60814a8d839cb5c50262e87ff9196e41b6e7d69a))


## v8.10.0 (2026-10-01)

### Features

- **evaluators**: Add extensions/metadata for additional fields that we want to pass as context to
  execution of evaluator ([#276](https://github.com/agentcontrol/agent-control/pull/276),
  [`4e6b025`](https://github.com/agentcontrol/agent-control/commit/4e6b02530559baec320b3f7b25a9fe37969f6202))


## v8.9.0 (2026-10-01)

### Bug Fixes

- **evaluators**: Normalize records with galileo-core
  ([#277](https://github.com/agentcontrol/agent-control/pull/277),
  [`a0d2660`](https://github.com/agentcontrol/agent-control/commit/a0d266074c69344abd1d323f5262f9cddfc4a858))

- **sdk**: Resolve all condition leaf selectors into control event input
  ([#269](https://github.com/agentcontrol/agent-control/pull/269),
  [`b7a76cf`](https://github.com/agentcontrol/agent-control/commit/b7a76cf83d8ba6896dcd735ecd239de267ba381b))

- **server**: Annotate SQLAlchemy result rows for 2.1 type inference [SAO-17580]
  ([#272](https://github.com/agentcontrol/agent-control/pull/272),
  [`ad6a257`](https://github.com/agentcontrol/agent-control/commit/ad6a257ce9055c384ab6d1278f85ef15fabfbf87))

- **server**: Reject malformed runtime-token target context before authorization [SAO-17522]
  ([#268](https://github.com/agentcontrol/agent-control/pull/268),
  [`364ff45`](https://github.com/agentcontrol/agent-control/commit/364ff454d14ebf3e92cb3faaad6d0686ef541b9c))

- **server**: Repair Orbit binding ID auth and preserve legacy upstreams [SAO-17527]
  ([#273](https://github.com/agentcontrol/agent-control/pull/273),
  [`06dc211`](https://github.com/agentcontrol/agent-control/commit/06dc2117bb299416c1afb4c84a05ca4b580f91de))

### Chores

- **release**: Ts sdk v3.3.0 [skip ci]
  ([`f617522`](https://github.com/agentcontrol/agent-control/commit/f61752272d274ae4b6b1c278ff98cabd9c96a1fb))

### Features

- **evaluators**: Add shared galileo record factory to convert step to galileo models
  ([#267](https://github.com/agentcontrol/agent-control/pull/267),
  [`bd7d91f`](https://github.com/agentcontrol/agent-control/commit/bd7d91fe1bee33bfb27ac686c47d539cfe675d58))


## v8.8.0 (2026-09-22)

### Bug Fixes

- **sdk**: The 502 in api ([#265](https://github.com/agentcontrol/agent-control/pull/265),
  [`806eb68`](https://github.com/agentcontrol/agent-control/commit/806eb68b31d0ed17edd5cb6cb4632a04a1a1651f))

### Chores

- **release**: Ts sdk v3.2.0 [skip ci]
  ([`bd90753`](https://github.com/agentcontrol/agent-control/commit/bd90753a900f446f92bc82694f90823ed11acf64))

### Features

- **sdk**: Add step_type as input parameter to the control decorator and evaluate_controls function
  ([#262](https://github.com/agentcontrol/agent-control/pull/262),
  [`9d12df0`](https://github.com/agentcontrol/agent-control/commit/9d12df09b680f01f34a48d46de0ad81fbd823ab1))


## v8.7.0 (2026-09-08)

### Features

- **evaluators**: Add AgentControl support for Orbit preset SLM scorer invocation
  ([#259](https://github.com/agentcontrol/agent-control/pull/259),
  [`5a29c45`](https://github.com/agentcontrol/agent-control/commit/5a29c45df1e4aa11ae7a1ae1b1f54e6219f93eb9))


## v8.6.0 (2026-08-21)

### Features

- **sdk**: Add optional traceprovider parameter
  ([#260](https://github.com/agentcontrol/agent-control/pull/260),
  [`c22fb91`](https://github.com/agentcontrol/agent-control/commit/c22fb911d63b36354a8f3138a95ada7dcde5cb9f))


## v8.5.0 (2026-08-14)

### Features

- **sdk**: Add out of the box controls - part 1
  ([#246](https://github.com/agentcontrol/agent-control/pull/246),
  [`45dea6d`](https://github.com/agentcontrol/agent-control/commit/45dea6d965a92cffd32bea13567c10aac946c962))

- **server**: Configurable runtime-token header to avoid gateway Authorization collision [HYBIM-866]
  ([#258](https://github.com/agentcontrol/agent-control/pull/258),
  [`e6c00b2`](https://github.com/agentcontrol/agent-control/commit/e6c00b2991ac37909df2f7f375b15a2ea03ec520))


## v8.4.0 (2026-07-27)

### Features

- **server**: Support optionally disabling uvicorn access logs
  ([#255](https://github.com/agentcontrol/agent-control/pull/255),
  [`57129fd`](https://github.com/agentcontrol/agent-control/commit/57129fd0ed3de65793e55aaa070e945d15e11686))


## v8.3.0 (2026-07-13)

### Features

- **evaluators**: Add defenseclaw evaluator
  ([#248](https://github.com/agentcontrol/agent-control/pull/248),
  [`2274ca8`](https://github.com/agentcontrol/agent-control/commit/2274ca8980e07f1f071b144b46ce67a1e36f16b9))


## v8.2.0 (2026-06-25)

### Features

- **evaluators**: New api from runners-api
  ([#242](https://github.com/agentcontrol/agent-control/pull/242),
  [`b38bf08`](https://github.com/agentcontrol/agent-control/commit/b38bf08e343ae11cee37ccc543deb05dcd862eaf))


## v8.1.2 (2026-06-20)

### Chores

- **ci**: Trigger 8.1.2 release ([#244](https://github.com/agentcontrol/agent-control/pull/244),
  [`e40c8e2`](https://github.com/agentcontrol/agent-control/commit/e40c8e24b96e5dfb4e582863ad2b28c9bf53c134))


## v8.1.1 (2026-06-20)

### Bug Fixes

- **evaluators**: Use SQLGlot native extra without direct sqlglotc pin
  ([#243](https://github.com/agentcontrol/agent-control/pull/243),
  [`6884ce9`](https://github.com/agentcontrol/agent-control/commit/6884ce9c16f85763f029ffba99867993548fc2ae))

### Chores

- **release**: Ts sdk v3.1.0 [skip ci]
  ([`6df65f4`](https://github.com/agentcontrol/agent-control/commit/6df65f4385f17b24709e7e2ee3510b5f1042a356))


## v8.1.0 (2026-06-17)

### Bug Fixes

- **evaluators**: Configure Luna scorer API URL
  ([#237](https://github.com/agentcontrol/agent-control/pull/237),
  [`fc516f0`](https://github.com/agentcontrol/agent-control/commit/fc516f05dc8fbb71a35db2831e617e0a222e5f87))

- **server**: Use plain psycopg with OS libpq
  ([#241](https://github.com/agentcontrol/agent-control/pull/241),
  [`45a33a5`](https://github.com/agentcontrol/agent-control/commit/45a33a5528cdf480bb0510488fd9312f38760d5e))

### Chores

- **release**: Ts sdk v3.0.0 [skip ci]
  ([`09c5a54`](https://github.com/agentcontrol/agent-control/commit/09c5a54602be281761525e891a4694c75addfe46))

### Features

- **engine**: Add evaluation runtime tuning
  ([#239](https://github.com/agentcontrol/agent-control/pull/239),
  [`2f1e5fe`](https://github.com/agentcontrol/agent-control/commit/2f1e5fe28bd0bde7bb7b6f32aa6d1dc196eeb89e))

- **server**: Bound database connection pool
  ([#236](https://github.com/agentcontrol/agent-control/pull/236),
  [`80aea8f`](https://github.com/agentcontrol/agent-control/commit/80aea8f4675b3d0677bbcbbfe3c657640a40a761))


## v8.0.0 (2026-06-05)

### Bug Fixes

- **evaluators**: Remove Luna2 evaluator
  ([#234](https://github.com/agentcontrol/agent-control/pull/234),
  [`ccc4fc6`](https://github.com/agentcontrol/agent-control/commit/ccc4fc6d4dc3228169d9db0178d14596349739f1))

- **server**: Harden auth upstream connection handling
  ([#235](https://github.com/agentcontrol/agent-control/pull/235),
  [`16d0115`](https://github.com/agentcontrol/agent-control/commit/16d0115a53289d34b92952210abe7b704ac9b10b))

### Chores

- **release**: Ts sdk v2.6.0 [skip ci]
  ([`a953da5`](https://github.com/agentcontrol/agent-control/commit/a953da57638da489a5e5f448c3ee13c170487de2))


## v7.10.0 (2026-05-27)

### Bug Fixes

- **sdk-ts**: Normalize generated client
  ([#231](https://github.com/agentcontrol/agent-control/pull/231),
  [`1c097d2`](https://github.com/agentcontrol/agent-control/commit/1c097d224f3dad4eda1e6fe3e8bed828d8e4f7e8))

- **server**: Scope auth upstream CA to HTTP provider
  ([#232](https://github.com/agentcontrol/agent-control/pull/232),
  [`7a0ce21`](https://github.com/agentcontrol/agent-control/commit/7a0ce21249e65f2d4c8064eeee828147db7451c4))

### Features

- **evaluators**: Add new lluna client
  ([#213](https://github.com/agentcontrol/agent-control/pull/213),
  [`f65beb9`](https://github.com/agentcontrol/agent-control/commit/f65beb9d14dca8248c35a620d47af3298f1fe5e7))


## v7.9.0 (2026-05-25)

### Features

- **server**: Add control clone-and-bind endpoint
  ([#229](https://github.com/agentcontrol/agent-control/pull/229),
  [`1728bf9`](https://github.com/agentcontrol/agent-control/commit/1728bf9a89d76cdb19732c3b87ce2c9a4382df4e))

- **server**: Allow host-owned logging setup
  ([#227](https://github.com/agentcontrol/agent-control/pull/227),
  [`c0fd159`](https://github.com/agentcontrol/agent-control/commit/c0fd15903b0219973c910a1d301b60ed477ffcac))


## v7.8.1 (2026-05-20)

### Bug Fixes

- **server**: Make observability migration retry-safe
  ([#226](https://github.com/agentcontrol/agent-control/pull/226),
  [`b9dd00d`](https://github.com/agentcontrol/agent-control/commit/b9dd00d5e5a5c4223c5b19fcfff69b3d9d084b80))

### Continuous Integration

- **ci**: Upload release assets with gh
  ([#225](https://github.com/agentcontrol/agent-control/pull/225),
  [`d366ba4`](https://github.com/agentcontrol/agent-control/commit/d366ba4d33d82337253b24222cc5bb7b48a9238a))


## v7.8.0 (2026-05-15)

### Bug Fixes

- **examples**: Declare local SDK workspace deps
  ([#222](https://github.com/agentcontrol/agent-control/pull/222),
  [`d22aa1d`](https://github.com/agentcontrol/agent-control/commit/d22aa1d6e25330455cbdb09b150bf51b9ff59158))

- **sdk**: Get trace context from provider
  ([#211](https://github.com/agentcontrol/agent-control/pull/211),
  [`1efe30f`](https://github.com/agentcontrol/agent-control/commit/1efe30f8a62800575c87b3c8459f9a93e46532a2))

- **server**: Prevent migration lock transactions
  ([#224](https://github.com/agentcontrol/agent-control/pull/224),
  [`e65a2f4`](https://github.com/agentcontrol/agent-control/commit/e65a2f46b91ca3ed05e2f233488823860ae037db))

- **ui**: Fix editing of controls in the UI
  ([#218](https://github.com/agentcontrol/agent-control/pull/218),
  [`981e33d`](https://github.com/agentcontrol/agent-control/commit/981e33d40f2ffc31dc9454b433a5b9aeae1ec4a9))

### Features

- **sdk**: Add otel support ([#177](https://github.com/agentcontrol/agent-control/pull/177),
  [`9530368`](https://github.com/agentcontrol/agent-control/commit/9530368ff7d609106db600715724ba9ee1dbcaff))

- **sdk**: Add runtime token auth ([#215](https://github.com/agentcontrol/agent-control/pull/215),
  [`6cc0f38`](https://github.com/agentcontrol/agent-control/commit/6cc0f38b89e3870f44aa46e508e29431f8713e0d))

- **server**: Add runtime auth and namespace scoping
  ([#214](https://github.com/agentcontrol/agent-control/pull/214),
  [`56e44fe`](https://github.com/agentcontrol/agent-control/commit/56e44fe4cfd2e2952ced5e8428c271082c34a09e))

- **server**: Migrate controls routes to auth framework
  ([#212](https://github.com/agentcontrol/agent-control/pull/212),
  [`764bd4b`](https://github.com/agentcontrol/agent-control/commit/764bd4bc765c87b4c3027ba99531cdbccade39fb))


## Unreleased

### Changed

- **sdk**: Strict `runtime_auth_mode="jwt"` evaluation requests now require both
  `target_type` and `target_id`; missing target context raises an error instead
  of falling back to API-key auth.

## v7.7.0 (2026-05-07)

### Bug Fixes

- **server**: Add httpx to runtime dependencies
  ([#205](https://github.com/agentcontrol/agent-control/pull/205),
  [`b4dff6f`](https://github.com/agentcontrol/agent-control/commit/b4dff6f08d6cc35879b119c3d4218676253f22ae))

### Chores

- **release**: Ts sdk v2.5.0 [skip ci]
  ([`7da7bf1`](https://github.com/agentcontrol/agent-control/commit/7da7bf1f700f192dd21c0b08db041d7aa8d46e4f))

### Continuous Integration

- **server**: Publish agent-control-server to PyPI
  ([#210](https://github.com/agentcontrol/agent-control/pull/210),
  [`3b286ec`](https://github.com/agentcontrol/agent-control/commit/3b286ecaea19e87ac3d7300daba7ba3f79634879))

### Features

- **sdk**: Add config driven sink selection
  ([#176](https://github.com/agentcontrol/agent-control/pull/176),
  [`64c169f`](https://github.com/agentcontrol/agent-control/commit/64c169f15c0506043a76cd80fdc057bb3798fb32))

- **sdk-ts**: Expose debug logger option
  ([`66aba97`](https://github.com/agentcontrol/agent-control/commit/66aba97435dc2e4cdbcd43f37957384811c61ad1))

- **server**: Bundle migrations in wheel and add agent-control-migrate
  ([#209](https://github.com/agentcontrol/agent-control/pull/209),
  [`8c5c35e`](https://github.com/agentcontrol/agent-control/commit/8c5c35ecbdc6b8d0fa98c8b7d3596a54ece022ad))

- **server**: Namespace scoping and control bindings
  ([#203](https://github.com/agentcontrol/agent-control/pull/203),
  [`15ed4fd`](https://github.com/agentcontrol/agent-control/commit/15ed4fd2bb90bba58c954bb1fc573639efdc30ef))

- **server**: Pluggable request-auth framework (management + runtime)
  ([#204](https://github.com/agentcontrol/agent-control/pull/204),
  [`fae0ad3`](https://github.com/agentcontrol/agent-control/commit/fae0ad31dd53f75a8a332ad887c5ac63f2b847d9))

### Refactoring

- **models**: Share control definition runtime fields
  ([#202](https://github.com/agentcontrol/agent-control/pull/202),
  [`09653e3`](https://github.com/agentcontrol/agent-control/commit/09653e38cfc2ad9986ff308affc7493f0e255566))


## v7.6.0 (2026-04-22)

### Bug Fixes

- **examples**: Fix crewai examples ([#179](https://github.com/agentcontrol/agent-control/pull/179),
  [`9004ea3`](https://github.com/agentcontrol/agent-control/commit/9004ea3a7ac15c28dc1dcae83f6758df33be2627))

### Chores

- **release**: Ts sdk v2.4.0 [skip ci]
  ([`694067c`](https://github.com/agentcontrol/agent-control/commit/694067c860dd04ca802126c465ee5525f1de70f9))

### Features

- **sdk**: Add external sink ([#175](https://github.com/agentcontrol/agent-control/pull/175),
  [`45f3645`](https://github.com/agentcontrol/agent-control/commit/45f3645ae3a7815d2c59cfa6629f7d65906d093b))

- **server**: Phase 0: add control version history and soft-delete unusable legacy controls
  ([#172](https://github.com/agentcontrol/agent-control/pull/172),
  [`e5b2b33`](https://github.com/agentcontrol/agent-control/commit/e5b2b33ce86cdfbd395d5ee03652ba4baabe23a2))


## v7.5.0 (2026-04-20)

### Bug Fixes

- **docker**: Use 5432 for agent control server pg connection"
  ([`c464e50`](https://github.com/agentcontrol/agent-control/commit/c464e500d45a9dc7df072697d41126e73757001a))

### Chores

- Update docs URLs from v2docs to docs.galileo.ai
  ([#171](https://github.com/agentcontrol/agent-control/pull/171),
  [`5c23e07`](https://github.com/agentcontrol/agent-control/commit/5c23e079e39d8b773b3af6d9d978797284c81608))

- **release**: Ts sdk v2.3.0 [skip ci]
  ([`d7f309a`](https://github.com/agentcontrol/agent-control/commit/d7f309a2f245ea2d57067768e25d3de52577b478))

### Features

- **evaluators**: Add built-in budget evaluator for per-agent cost tracking
  ([#144](https://github.com/agentcontrol/agent-control/pull/144),
  [`d4ce113`](https://github.com/agentcontrol/agent-control/commit/d4ce113488c42e47cbba9364f47a2905e4cc5b35))

- **server**: Align condition and template depth limits
  ([#166](https://github.com/agentcontrol/agent-control/pull/166),
  [`03f402e`](https://github.com/agentcontrol/agent-control/commit/03f402e4ddf36697579f2e6a4d4a9d279cb39ce1))

- **server**: Refactor server ingestion to sink
  ([#165](https://github.com/agentcontrol/agent-control/pull/165),
  [`6791d73`](https://github.com/agentcontrol/agent-control/commit/6791d738868eb80e52fa9a04e3d9a1c8dc835fec))


## v7.4.1 (2026-04-14)

### Documentation

- **server**: Update README.md ([#168](https://github.com/agentcontrol/agent-control/pull/168),
  [`275d305`](https://github.com/agentcontrol/agent-control/commit/275d305a7e6b89640900da9d943f5cde2d8d957d))

### Refactoring

- **models**: Reject legacy action values at API boundaries
  ([#163](https://github.com/agentcontrol/agent-control/pull/163),
  [`b965e66`](https://github.com/agentcontrol/agent-control/commit/b965e6697df1dca5ccc073ae0910311028a55e5c))


## v7.4.0 (2026-04-07)

### Chores

- **release**: Ts sdk v2.2.0 [skip ci]
  ([`fde5179`](https://github.com/agentcontrol/agent-control/commit/fde5179316d4c7892f9be54613edc2a1e5762c1c))

### Features

- **sdk**: Add telemetry package to support sinks
  ([#164](https://github.com/agentcontrol/agent-control/pull/164),
  [`2186ba1`](https://github.com/agentcontrol/agent-control/commit/2186ba18bfd7f61d96d2af455f34a29addc7b125))

- **sdk**: Default merge events in SDK
  ([#155](https://github.com/agentcontrol/agent-control/pull/155),
  [`5984a60`](https://github.com/agentcontrol/agent-control/commit/5984a6065ebf63c638ab9249b15b20bdc43464cf))

- **server**: Remove container name for dev postgres
  ([`92b2d13`](https://github.com/agentcontrol/agent-control/commit/92b2d1374fc5fc57c3708b16c1bd7f85c5efe4f1))

- **server**: Start local dev pg under docker compose project endign with dev
  ([`88bee63`](https://github.com/agentcontrol/agent-control/commit/88bee63d0a6901fed100d31223c70c553c50b036))

- **server,sdk, ui**: Control Templates
  ([#158](https://github.com/agentcontrol/agent-control/pull/158),
  [`78bb538`](https://github.com/agentcontrol/agent-control/commit/78bb5381c7b33a400a79310a4070feb2ca959752))

- **ui, server**: Intuitive JSON editing for Controls
  ([#151](https://github.com/agentcontrol/agent-control/pull/151),
  [`8c23cef`](https://github.com/agentcontrol/agent-control/commit/8c23cef2e8cf53d583c9b2425d6576a321061e57))


## v7.3.2 (2026-04-02)

### Bug Fixes

- **server**: Update docker-compose.dev.yml to use different container name
  ([`14d4c87`](https://github.com/agentcontrol/agent-control/commit/14d4c87130bbfceac0576b383abbd67fd3b63ac2))

### Refactoring

- **server, sdk, ui**: Collapse advisory control actions to observe
  ([#161](https://github.com/agentcontrol/agent-control/pull/161),
  [`8c25090`](https://github.com/agentcontrol/agent-control/commit/8c2509026c060d4a7ba92cd3b543c8d28e09f6a0))


## v7.3.1 (2026-04-01)

### Bug Fixes

- **server**: Omit null fields in control JSON editor
  ([#157](https://github.com/agentcontrol/agent-control/pull/157),
  [`0aa2f3c`](https://github.com/agentcontrol/agent-control/commit/0aa2f3c83fa8b74947a516025995ba1c49855e4e))


## v7.3.0 (2026-03-30)

### Bug Fixes

- **docs**: Add explicit shutdown to quickstart example
  ([#149](https://github.com/agentcontrol/agent-control/pull/149),
  [`b76014f`](https://github.com/agentcontrol/agent-control/commit/b76014f1132218448b93169b3c6350f62bac49ac))

- **sdk**: Use sync shutdown flush fallback
  ([#150](https://github.com/agentcontrol/agent-control/pull/150),
  [`90265ba`](https://github.com/agentcontrol/agent-control/commit/90265ba79132d8a8669f92948cf73568eb38fd5a))

- **server**: Remove unused evaluator config store
  ([#152](https://github.com/agentcontrol/agent-control/pull/152),
  [`dea2873`](https://github.com/agentcontrol/agent-control/commit/dea2873241004c9398909609d4b665808270290e))

### Features

- **evaluators**: Add starts_with/ends_with mode to list evaluator
  ([#154](https://github.com/agentcontrol/agent-control/pull/154),
  [`bf1f7d7`](https://github.com/agentcontrol/agent-control/commit/bf1f7d7cf271a231a165699d44f726467b49bd50))

- **sdk**: [Enterprise Integration]: Add provider agnostic traceing
  ([#145](https://github.com/agentcontrol/agent-control/pull/145),
  [`f1ca27c`](https://github.com/agentcontrol/agent-control/commit/f1ca27ccac5f6666f997c876598ef1bcbbae0b6d))


## v7.2.0 (2026-03-26)

### Bug Fixes

- **infra**: Rename dev pg container name
  ([`c5354e3`](https://github.com/agentcontrol/agent-control/commit/c5354e3373c8502debfc77bc1fa03c05e53cd542))

- **ui**: Improve edit control ux, no layout shift, consistent spacing
  ([#122](https://github.com/agentcontrol/agent-control/pull/122),
  [`76d67b9`](https://github.com/agentcontrol/agent-control/commit/76d67b9c99ff34497ccd38ec3b7a78f9c09f41d4))

### Chores

- **release**: Ts sdk v2.1.0 [skip ci]
  ([`1a6f731`](https://github.com/agentcontrol/agent-control/commit/1a6f7312693c6763808666c1e652a1552a334a00))

### Features

- **server**: Override PG password in dockerfile
  ([#148](https://github.com/agentcontrol/agent-control/pull/148),
  [`5d70c7d`](https://github.com/agentcontrol/agent-control/commit/5d70c7dc756e3dc99ec7f0a3703039add8792ad8))

- **server**: Override PG password in dockerfile
  ([#143](https://github.com/agentcontrol/agent-control/pull/143),
  [`b364cab`](https://github.com/agentcontrol/agent-control/commit/b364cab186ab7d81bb945c7a4577dd342d5748f5))

- **ui**: Add full control JSON editing and create-from-JSON
  ([#147](https://github.com/agentcontrol/agent-control/pull/147),
  [`e685ed0`](https://github.com/agentcontrol/agent-control/commit/e685ed0cf21325b637647a4b61ac0b0c31fbb539))


## v7.1.0 (2026-03-20)

### Bug Fixes

- **server**: Require control data on create
  ([#139](https://github.com/agentcontrol/agent-control/pull/139),
  [`3e4935b`](https://github.com/agentcontrol/agent-control/commit/3e4935b1efadfa542b061543e1ed3d2070236740))

- **server**: Separate compose host port overrides from runtime ports
  ([#137](https://github.com/agentcontrol/agent-control/pull/137),
  [`da05f98`](https://github.com/agentcontrol/agent-control/commit/da05f98f39703a8119861daa72fcf57d30f795f6))

### Chores

- **release**: Ts sdk v2.0.0 [skip ci]
  ([`8b6e3f5`](https://github.com/agentcontrol/agent-control/commit/8b6e3f5f7c188da97a9ceb0e2123618711b90e12))

- **sdk-ts**: Regenerate generated client for release
  ([#133](https://github.com/agentcontrol/agent-control/pull/133),
  [`6f95035`](https://github.com/agentcontrol/agent-control/commit/6f9503542165182c75791cd7db5d0bcba2132009))

### Documentation

- **docs**: Add in-repo testing guide
  ([#134](https://github.com/agentcontrol/agent-control/pull/134),
  [`4ff2a0a`](https://github.com/agentcontrol/agent-control/commit/4ff2a0a2ea36811d2198fb54fed1145df555d355))

### Features

- **examples**: Feat/crewai examples expansion port
  ([#142](https://github.com/agentcontrol/agent-control/pull/142),
  [`905e83b`](https://github.com/agentcontrol/agent-control/commit/905e83b8252e71b2449a156f73c9d97576c017b1))


## v7.0.0 (2026-03-17)

### Bug Fixes

- **server**: Reject empty string list evaluator values
  ([#121](https://github.com/agentcontrol/agent-control/pull/121),
  [`2c55d27`](https://github.com/agentcontrol/agent-control/commit/2c55d27fc4e1b2b3235a2b672226e77f3365c1bf))

### Features

- **server**: Implement recursive control condition trees
  ([#115](https://github.com/agentcontrol/agent-control/pull/115),
  [`2ff4c12`](https://github.com/agentcontrol/agent-control/commit/2ff4c121723c1a304fecfd2e179e4b6f4c71af2b))


## v6.8.1 (2026-03-16)

### Bug Fixes

- **sdk**: Skip evaluation when no controls apply
  ([#124](https://github.com/agentcontrol/agent-control/pull/124),
  [`d2cd9f9`](https://github.com/agentcontrol/agent-control/commit/d2cd9f9aaa8a20df79e6b2bdd9a20263f510946e))

### Chores

- **evaluators**: Pin sqlglotc ([#131](https://github.com/agentcontrol/agent-control/pull/131),
  [`1d3ebcc`](https://github.com/agentcontrol/agent-control/commit/1d3ebcceff832dc7595329c2a36861260b2e9dda))

### Refactoring

- **server**: Standardize server env config prefixes
  ([#127](https://github.com/agentcontrol/agent-control/pull/127),
  [`bf494cc`](https://github.com/agentcontrol/agent-control/commit/bf494cc62be677ca81c444798afed0f8fc094b7e))


## v6.8.0 (2026-03-12)

### Bug Fixes

- **docs**: Clarify README quickstart flow
  ([#119](https://github.com/agentcontrol/agent-control/pull/119),
  [`317c626`](https://github.com/agentcontrol/agent-control/commit/317c6267812f4887bad8ca8742365c235809f60d))

- **docs**: Promote Google ADK plugin in README
  ([#99](https://github.com/agentcontrol/agent-control/pull/99),
  [`f038aa4`](https://github.com/agentcontrol/agent-control/commit/f038aa4cc048e331f59fa4bcc6df0c266f14953e))

- **evaluators**: Address Cisco AI Defense review issues
  ([#103](https://github.com/agentcontrol/agent-control/pull/103),
  [`81da81b`](https://github.com/agentcontrol/agent-control/commit/81da81bdab5b1a8d3ca4904b8cd9e4ed4843a5ba))

- **examples**: Shut down SDK in short-lived demos
  ([#85](https://github.com/agentcontrol/agent-control/pull/85),
  [`df43264`](https://github.com/agentcontrol/agent-control/commit/df432644ac14d27d10442779532ed98a0263ea88))

- **server**: Revert unwanted changes in server config
  ([#117](https://github.com/agentcontrol/agent-control/pull/117),
  [`d92e168`](https://github.com/agentcontrol/agent-control/commit/d92e168fe1c771f7f9824dc29d8d4b1a71501d8e))

- **ui**: Create flow - name trimming issue
  ([#93](https://github.com/agentcontrol/agent-control/pull/93),
  [`1a9759d`](https://github.com/agentcontrol/agent-control/commit/1a9759d0b187cf5ac3e846a61cb5b82ec9d5e2e0))

### Features

- **docs**: Simplify main README quick start v2
  ([#100](https://github.com/agentcontrol/agent-control/pull/100),
  [`7701c65`](https://github.com/agentcontrol/agent-control/commit/7701c65a49ad2a927b965122224e286784feb554))

### Refactoring

- **ui**: Add shared confirm modal utils
  ([#109](https://github.com/agentcontrol/agent-control/pull/109),
  [`a7b3802`](https://github.com/agentcontrol/agent-control/commit/a7b380235a37dbd9a52241b081b4f2222fd02c56))


## v6.7.2 (2026-03-12)

### Bug Fixes

- **sdk**: Fail closed on post-hook evaluation errors
  ([#114](https://github.com/agentcontrol/agent-control/pull/114),
  [`67f8fc1`](https://github.com/agentcontrol/agent-control/commit/67f8fc1a3dd81d7516f8961a2af7372bfd137681))


## v6.7.1 (2026-03-11)

### Bug Fixes

- **server**: Escape ILIKE pattern in evaluator-configs list endpoint
  ([#108](https://github.com/agentcontrol/agent-control/pull/108),
  [`cb6e89f`](https://github.com/agentcontrol/agent-control/commit/cb6e89f134bd8cea944bbb99419b3d4a26f98d50))


## v6.7.0 (2026-03-11)

### Bug Fixes

- **docs**: Add centered logo, header, and badges to README
  ([#92](https://github.com/agentcontrol/agent-control/pull/92),
  [`39c3cbf`](https://github.com/agentcontrol/agent-control/commit/39c3cbf02dc84770284463d3e8c755e2b511306c))

- **docs**: Cleanup readme ([#66](https://github.com/agentcontrol/agent-control/pull/66),
  [`eca0d6b`](https://github.com/agentcontrol/agent-control/commit/eca0d6b621f29f61cb6a87d04aae95f6e51ec454))

- **infra**: Remove UI service from docker-compose.yml
  ([#91](https://github.com/agentcontrol/agent-control/pull/91),
  [`330ef55`](https://github.com/agentcontrol/agent-control/commit/330ef55b5e369a647476ead4456b1331c6e683c9))

### Chores

- **docs**: Use dark icon for dark theme and vice versa
  ([#106](https://github.com/agentcontrol/agent-control/pull/106),
  [`f2de82a`](https://github.com/agentcontrol/agent-control/commit/f2de82afc7728262a47b30a7e1639003ef573b1b))

- **docs**: Use svg instead of png ([#101](https://github.com/agentcontrol/agent-control/pull/101),
  [`755ff57`](https://github.com/agentcontrol/agent-control/commit/755ff57adcb2d4f3f52d7f77ad18e3f2d2741176))

- **examples**: Update ts sdk to latest
  ([#96](https://github.com/agentcontrol/agent-control/pull/96),
  [`ceb003d`](https://github.com/agentcontrol/agent-control/commit/ceb003d0cbaf23844b67c5532b50e27690f4889a))

- **release**: Ts sdk v1.1.0 [skip ci]
  ([`8a9b62b`](https://github.com/agentcontrol/agent-control/commit/8a9b62b53b3f17f0bfeffa56423a47a445a1285b))

- **sdk**: Add credits to TypeScript SDK
  ([#107](https://github.com/agentcontrol/agent-control/pull/107),
  [`bf4e75d`](https://github.com/agentcontrol/agent-control/commit/bf4e75dcdea98d8de5ed113dd7f24497990f90bf))

### Features

- **docs**: Update README.md to accurately mention Strands Agents SDK
  ([#105](https://github.com/agentcontrol/agent-control/pull/105),
  [`84dfa57`](https://github.com/agentcontrol/agent-control/commit/84dfa57edd0020da147942e06bff065384bdcead))

- **evaluators**: Add Cisco AI Defense evaluator and examples
  ([#60](https://github.com/agentcontrol/agent-control/pull/60),
  [`52e2416`](https://github.com/agentcontrol/agent-control/commit/52e241657103f90ba4a6a54fefd68836db36fd16))

- **sdk**: Add Google ADK framework integration
  ([#83](https://github.com/agentcontrol/agent-control/pull/83),
  [`f2b53ee`](https://github.com/agentcontrol/agent-control/commit/f2b53eeb115bd9f178b00728604ec9f90211e283))


## v6.6.2 (2026-03-11)

### Bug Fixes

- **sdk): Revert "fix(sdk**: Bundle evaluators in sdk wheel"
  ([#90](https://github.com/agentcontrol/agent-control/pull/90),
  [`b516ea6`](https://github.com/agentcontrol/agent-control/commit/b516ea6375257b2116dc68f5974ffd833fd0f783))


## v6.6.1 (2026-03-11)

### Bug Fixes

- **sdk**: Bundle evaluators in sdk wheel
  ([#89](https://github.com/agentcontrol/agent-control/pull/89),
  [`ea5889a`](https://github.com/agentcontrol/agent-control/commit/ea5889a1de5cd79b7b4fd59b2a914ffb7294c158))


## v6.6.0 (2026-03-10)

### Bug Fixes

- **evaluators**: Migrate sqlglot rs extra to sqlglot c
  ([#86](https://github.com/agentcontrol/agent-control/pull/86),
  [`5e3e48c`](https://github.com/agentcontrol/agent-control/commit/5e3e48cb67b80e6035c074fba6e42cc652194813))

- **infra**: Fix docker compose to make ui work
  ([#82](https://github.com/agentcontrol/agent-control/pull/82),
  [`5edbb6b`](https://github.com/agentcontrol/agent-control/commit/5edbb6b89801a8d4a9c333f5de93081a9ce0c593))

- **ui**: Name update being saved now ([#87](https://github.com/agentcontrol/agent-control/pull/87),
  [`919672d`](https://github.com/agentcontrol/agent-control/commit/919672dc882df4f68cc54bbea08094ee0bf0d7dd))

- **ui**: Step name not getting saved ([#68](https://github.com/agentcontrol/agent-control/pull/68),
  [`13abef9`](https://github.com/agentcontrol/agent-control/commit/13abef990a6cff0b6cd4c705651a9d12f87de517))

### Documentation

- **docs**: Add performance benchmarks to README
  ([#67](https://github.com/agentcontrol/agent-control/pull/67),
  [`ae98043`](https://github.com/agentcontrol/agent-control/commit/ae98043078d8ab01365df111a8a4f89348cf13e6))

- **docs**: Add slack link to readme ([#81](https://github.com/agentcontrol/agent-control/pull/81),
  [`b58690a`](https://github.com/agentcontrol/agent-control/commit/b58690a1f5526e52bc4ee8b5a3f01d77e8f33e8a))

### Features

- **examples**: Add Google ADK Agent Control examples
  ([#69](https://github.com/agentcontrol/agent-control/pull/69),
  [`4b83542`](https://github.com/agentcontrol/agent-control/commit/4b83542e7885cda7dd28dff86fe107dc1af7911d))

- **sdk**: Add shutdown() and ashutdown() lifecycle API
  ([#70](https://github.com/agentcontrol/agent-control/pull/70),
  [`9e29d86`](https://github.com/agentcontrol/agent-control/commit/9e29d86cfae837954dfabd3f9984a30d4e1b1d93))

- **sdk**: Migrate strands integration to be a plugin
  ([#74](https://github.com/agentcontrol/agent-control/pull/74),
  [`897ece3`](https://github.com/agentcontrol/agent-control/commit/897ece36602943213f4423f41c5d353c46cd7d8f))

- **ui**: Serve exported Agent Control UI from the FastAPI server
  ([#71](https://github.com/agentcontrol/agent-control/pull/71),
  [`c140198`](https://github.com/agentcontrol/agent-control/commit/c1401985b65cfab3b77fc91cbdf494cc665c858f))


## v6.5.0 (2026-03-06)

### Bug Fixes

- **sdk**: Fix observability events not reaching the server
  ([#63](https://github.com/agentcontrol/agent-control/pull/63),
  [`70016db`](https://github.com/agentcontrol/agent-control/commit/70016db3089b65a970d81f16b2ef01556857ce2e))

### Documentation

- **docs**: Update Readme ([#58](https://github.com/agentcontrol/agent-control/pull/58),
  [`2ec07ce`](https://github.com/agentcontrol/agent-control/commit/2ec07ce2b45d18c673aa332661b0c30a3e4812bb))

### Features

- **sdk**: 57143 strands extra ([#59](https://github.com/agentcontrol/agent-control/pull/59),
  [`97f2518`](https://github.com/agentcontrol/agent-control/commit/97f25181ea4f36486cec4d195d074ccc3e077529))

- **server**: Enforce admin-only control-plane mutations
  ([#62](https://github.com/agentcontrol/agent-control/pull/62),
  [`579407f`](https://github.com/agentcontrol/agent-control/commit/579407f3f1cfb5bfcbaef9f2d0496e47634c3c3b))


## v6.4.0 (2026-03-05)

### Bug Fixes

- **ci**: Disable npm provenance for private TS SDK release
  ([#56](https://github.com/agentcontrol/agent-control/pull/56),
  [`ccb809f`](https://github.com/agentcontrol/agent-control/commit/ccb809f5f0f43ae10f7cc2c76b770352c49a4377))

- **docs**: Test all examples ([#16](https://github.com/agentcontrol/agent-control/pull/16),
  [`39e95c2`](https://github.com/agentcontrol/agent-control/commit/39e95c20dff4275fae9a44f305b0d1b354b3f24e))

- **sdk-ts**: Add conventional commits preset dependency
  ([#55](https://github.com/agentcontrol/agent-control/pull/55),
  [`540fe9d`](https://github.com/agentcontrol/agent-control/commit/540fe9df8fc69f223218ef2defbcc662ab3a902a))

- **sdk-ts**: Export npm token for semantic-release npm auth
  ([#54](https://github.com/agentcontrol/agent-control/pull/54),
  [`1b6b993`](https://github.com/agentcontrol/agent-control/commit/1b6b993eaed8c63ea4e61b21bc4fb27accaa2a49))

### Chores

- **docs**: Add npm badge ([#50](https://github.com/agentcontrol/agent-control/pull/50),
  [`b02b012`](https://github.com/agentcontrol/agent-control/commit/b02b01219f9079da420d75a1aee32262b150c76c))

- **release**: Ts sdk v1.0.0 [skip ci]
  ([`dfcc688`](https://github.com/agentcontrol/agent-control/commit/dfcc6888fd95c1743eb6f21a818945d19fba256f))

- **release**: Ts sdk v1.0.1 [skip ci]
  ([`f2a8497`](https://github.com/agentcontrol/agent-control/commit/f2a8497d42af12dcae7438e3b5a35914be600bec))

- **sdk-ts**: Make semantic-release workflow manual-only
  ([#53](https://github.com/agentcontrol/agent-control/pull/53),
  [`fe33556`](https://github.com/agentcontrol/agent-control/commit/fe33556c1b964cfc8204d0b6a5470a47a7bb8119))

### Features

- **infra**: Publish UI image and add compose UI service
  ([#57](https://github.com/agentcontrol/agent-control/pull/57),
  [`207c1af`](https://github.com/agentcontrol/agent-control/commit/207c1af3dec13b931abd1d9d2fcaa66ecbb2dc72))


## v6.3.0 (2026-03-04)

### Bug Fixes

- **ci**: Correct galileo contrib path in release build script
  ([#51](https://github.com/agentcontrol/agent-control/pull/51),
  [`2de6013`](https://github.com/agentcontrol/agent-control/commit/2de601338314b881f59847a5244b4226c74239f6))

### Features

- **sdk-ts**: Automate semantic-release for npm publishing
  ([#52](https://github.com/agentcontrol/agent-control/pull/52),
  [`2b43958`](https://github.com/agentcontrol/agent-control/commit/2b43958b6b2e850a044869f6f417194e1cb79d43))


## v6.2.0 (2026-03-04)

### Bug Fixes

- **docs**: Update Contributing Guide ([#8](https://github.com/agentcontrol/agent-control/pull/8),
  [`10b34c8`](https://github.com/agentcontrol/agent-control/commit/10b34c8bd4a3502b7844bc6daded4a08fde50442))

### Features

- **server**: Optional Policy and many to many relationships
  ([#41](https://github.com/agentcontrol/agent-control/pull/41),
  [`1a62746`](https://github.com/agentcontrol/agent-control/commit/1a627465a9266c6176f391e8f84f10304ba6a472))


## v6.1.0 (2026-03-03)

### Bug Fixes

- **docs**: Add setup script ([#49](https://github.com/agentcontrol/agent-control/pull/49),
  [`7a212c3`](https://github.com/agentcontrol/agent-control/commit/7a212c3d182ba3e07e56b0131957315b788f553a))

- **sdk**: 54253 add steer action and example
  ([#38](https://github.com/agentcontrol/agent-control/pull/38),
  [`bf2380a`](https://github.com/agentcontrol/agent-control/commit/bf2380aea5c879c77feb8f84a7fa14be5aa658b8))

### Features

- **sdk**: Refresh controls in a background loop
  ([#43](https://github.com/agentcontrol/agent-control/pull/43),
  [`03f826d`](https://github.com/agentcontrol/agent-control/commit/03f826d3e02f844d81c1a70ae4ea621a1788f9c7))


## v6.0.0 (2026-02-27)

### Bug Fixes

- **docs**: Update readme ([#37](https://github.com/agentcontrol/agent-control/pull/37),
  [`7531d83`](https://github.com/agentcontrol/agent-control/commit/7531d8309d4755d9ceddf4a2d840c147b36a6e14))

- **sdk**: A bug in docker file ([#46](https://github.com/agentcontrol/agent-control/pull/46),
  [`12d1794`](https://github.com/agentcontrol/agent-control/commit/12d1794e3e7218eef10e371e12b001774bd81a68))

- **server**: Feature/56688 fix docker and create bash
  ([#45](https://github.com/agentcontrol/agent-control/pull/45),
  [`7277e27`](https://github.com/agentcontrol/agent-control/commit/7277e2730c16e717ad5ba8248b946252b22e69cb))

- **server**: Feature/56688 fix image bug
  ([#48](https://github.com/agentcontrol/agent-control/pull/48),
  [`71e6b44`](https://github.com/agentcontrol/agent-control/commit/71e6b44f3cdee26c7a97a2cfc0ef6223e52bdb3a))

- **server**: Fix alembic migrations ([#47](https://github.com/agentcontrol/agent-control/pull/47),
  [`c19c17c`](https://github.com/agentcontrol/agent-control/commit/c19c17c6359b031bf5d69e81bfe72054bd09f40c))

- **ui**: Selector subpaths issue ([#34](https://github.com/agentcontrol/agent-control/pull/34),
  [`79cb776`](https://github.com/agentcontrol/agent-control/commit/79cb776032cedfacac5f9480151acf184a9921a3))

### Features

- **sdk**: Ship TypeScript SDK with deterministic method naming
  ([#32](https://github.com/agentcontrol/agent-control/pull/32),
  [`a76e9b0`](https://github.com/agentcontrol/agent-control/commit/a76e9b005a99b3d23eca9d77e498c3c6f0476559))

- **server**: Add initAgent conflict_mode overwrite mode with SDK defaults
  ([#40](https://github.com/agentcontrol/agent-control/pull/40),
  [`f3ed2b8`](https://github.com/agentcontrol/agent-control/commit/f3ed2b8a3207ff8fca324e0d01bdc33d768ce137))

- **server**: Hard-cut migrate to remove agent UUID
  ([#44](https://github.com/agentcontrol/agent-control/pull/44),
  [`ee322c9`](https://github.com/agentcontrol/agent-control/commit/ee322c93eb91f69a04895685176e4977bac21c15))

- **ui**: Allow to delete control ([#39](https://github.com/agentcontrol/agent-control/pull/39),
  [`7dc4ca3`](https://github.com/agentcontrol/agent-control/commit/7dc4ca3e3d6b38c7cacfdabca18b28a0ed310b58))

- **ui**: Steps dropdown rendered based on api return values
  ([#36](https://github.com/agentcontrol/agent-control/pull/36),
  [`a2aca43`](https://github.com/agentcontrol/agent-control/commit/a2aca43979d6089969408c3ee29f53a749b5cf1c))

- **ui**: Update agent control icon and favicon
  ([#42](https://github.com/agentcontrol/agent-control/pull/42),
  [`19af8fa`](https://github.com/agentcontrol/agent-control/commit/19af8faf26d5fb3dd895500f63108351cb77164b))


## v5.2.0 (2026-02-20)

### Bug Fixes

- **sdk**: Add step_name as parameter to control
  ([#25](https://github.com/agentcontrol/agent-control/pull/25),
  [`19ade9d`](https://github.com/agentcontrol/agent-control/commit/19ade9dcd69e264a62ccedf711722ef891d1b407))

- **sdk**: Emit observability events for SDK-evaluated controls and fix non_matches propagation
  ([#24](https://github.com/agentcontrol/agent-control/pull/24),
  [`6a9da69`](https://github.com/agentcontrol/agent-control/commit/6a9da69aeb89a0a0a207f05fcbb03f1260faa40e))

- **server**: Enforce public-safe API error responses
  ([#20](https://github.com/agentcontrol/agent-control/pull/20),
  [`e50d817`](https://github.com/agentcontrol/agent-control/commit/e50d817e2b81347c9143dcae8d461e7e3e581fd9))

- **ui**: Json validation ([#10](https://github.com/agentcontrol/agent-control/pull/10),
  [`a0cd5af`](https://github.com/agentcontrol/agent-control/commit/a0cd5af4a05a01fa7e5f8824001659ebc6bee7bc))

- **ui**: UI feedback fixes ([#27](https://github.com/agentcontrol/agent-control/pull/27),
  [`6004761`](https://github.com/agentcontrol/agent-control/commit/60047619ccbd1876100a38e02537d6987d8a02f7))

### Chores

- **ui**: Docs updates ([#21](https://github.com/agentcontrol/agent-control/pull/21),
  [`081a578`](https://github.com/agentcontrol/agent-control/commit/081a5784b360760983818dce2fbd55b91477bcd8))

- **ui**: Md cleanup ([#22](https://github.com/agentcontrol/agent-control/pull/22),
  [`744ea11`](https://github.com/agentcontrol/agent-control/commit/744ea1167497ccc43ee55194b800dce7f8d3a9ff))

- **ui**: UI feedback ([#17](https://github.com/agentcontrol/agent-control/pull/17),
  [`fbd6419`](https://github.com/agentcontrol/agent-control/commit/fbd6419468d5c1c6acee61c061f0ad6eee6e588e))

- **ui**: Update jds to latest ([#31](https://github.com/agentcontrol/agent-control/pull/31),
  [`bb3c5d0`](https://github.com/agentcontrol/agent-control/commit/bb3c5d0181cac81a697660b8d08bb84be88340c6))

### Features

- **evaluators**: Add required_column_values for multi-tenant SQL validation
  ([#30](https://github.com/agentcontrol/agent-control/pull/30),
  [`532386c`](https://github.com/agentcontrol/agent-control/commit/532386cb933e5d3f07c0939f41701500ef4f4007))

- **sdk**: Auto-populate init() steps from @control() decorators
  ([#23](https://github.com/agentcontrol/agent-control/pull/23),
  [`dc0f2a4`](https://github.com/agentcontrol/agent-control/commit/dc0f2a4061143a8e6de6a4a35677d229f14d03f9))


## v5.1.0 (2026-02-05)

### Documentation

- **examples**: Update examples and docs for evaluators reorganization
  ([#19](https://github.com/agentcontrol/agent-control/pull/19),
  [`9cb1851`](https://github.com/agentcontrol/agent-control/commit/9cb1851c442536aeb344bdbd889629167984e7da))

### Features

- **sdk**: Export ControlScope, ControlMatch, and EvaluatorResult models
  ([#18](https://github.com/agentcontrol/agent-control/pull/18),
  [`0d49cad`](https://github.com/agentcontrol/agent-control/commit/0d49cad9da5c9e76c32d652fadbc69cec698a611))


## v5.0.0 (2026-02-05)

### Bug Fixes

- **docs**: Add Example for Evaluator Extension
  ([#3](https://github.com/agentcontrol/agent-control/pull/3),
  [`c2a70b3`](https://github.com/agentcontrol/agent-control/commit/c2a70b335fb55481ad63b367ca87ba46de085343))

- **docs**: Update README ([#2](https://github.com/agentcontrol/agent-control/pull/2),
  [`379bb15`](https://github.com/agentcontrol/agent-control/commit/379bb158700b93aa549ef00eda57ccc2f88cb71f))

- **infra**: Install engine/evaluators in server image
  ([#14](https://github.com/agentcontrol/agent-control/pull/14),
  [`d5ae157`](https://github.com/agentcontrol/agent-control/commit/d5ae1571071afd34a00b376e650d9e1ce02f0b2d))

- **models**: Use StrEnum for error enums
  ([#12](https://github.com/agentcontrol/agent-control/pull/12),
  [`3f41c9f`](https://github.com/agentcontrol/agent-control/commit/3f41c9f974ba5afe873f30197aba7f2ff142f616))

- **server**: Reject initAgent UUID/name mismatch
  ([#13](https://github.com/agentcontrol/agent-control/pull/13),
  [`19d61ff`](https://github.com/agentcontrol/agent-control/commit/19d61ff1e1605925162eca31bacbe35eddeb5c17))

### Features

- **sdk**: Get Agent Controls from SDK Init
  ([#15](https://github.com/agentcontrol/agent-control/pull/15),
  [`a485f93`](https://github.com/agentcontrol/agent-control/commit/a485f93e15e49ddb975dee4bf4e24dfa3310d976))

### Refactoring

- **evaluators**: Split into builtin + extra packages for PyPI
  ([#5](https://github.com/agentcontrol/agent-control/pull/5),
  [`0e0a78a`](https://github.com/agentcontrol/agent-control/commit/0e0a78a9fa9c39a5709299c2e3d77c0609110280))

### Breaking Changes

- **evaluators**: Evaluator reorganization with new package structure


## v4.0.0 (2026-02-03)

### Bug Fixes

- Add tab level route ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Close all modals on success ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Limit height of tables ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- **ci**: Fix release ([#11](https://github.com/agentcontrol/agent-control/pull/11),
  [`9dd3dd7`](https://github.com/agentcontrol/agent-control/commit/9dd3dd795227f1d1db62e5ce2e8b336fe1c909f1))

- **models**: Update StatsRequest to match split API endpoints
  ([#6](https://github.com/agentcontrol/agent-control/pull/6),
  [`a0fa597`](https://github.com/agentcontrol/agent-control/commit/a0fa5977bdba2080612ac43320de3e786748e865))

- **sdk**: Enforce UUID agent IDs ([#9](https://github.com/agentcontrol/agent-control/pull/9),
  [`5ccdbd0`](https://github.com/agentcontrol/agent-control/commit/5ccdbd04c73b50e86362ca3e4204cb0e84fa1b5c))

- **tests**: Avoid init agent UUID conflicts
  ([#9](https://github.com/agentcontrol/agent-control/pull/9),
  [`5ccdbd0`](https://github.com/agentcontrol/agent-control/commit/5ccdbd04c73b50e86362ca3e4204cb0e84fa1b5c))

### Chores

- Control name error rendering ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Fix tests ([#4](https://github.com/agentcontrol/agent-control/pull/4),
  [`dda9f70`](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))

- Folder structure cleanup and update tests
  ([#4](https://github.com/agentcontrol/agent-control/pull/4),
  [`dda9f70`](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))

- Initial set of fixes for monitoring ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Observability minor fixes, code refactoring
  ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Remove scrollarea for sticky header to work.
  ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Return agent name and id with list of controls
  ([#4](https://github.com/agentcontrol/agent-control/pull/4),
  [`dda9f70`](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))

- **tests**: Remove obsolete MemoryEventStore tests
  ([#6](https://github.com/agentcontrol/agent-control/pull/6),
  [`a0fa597`](https://github.com/agentcontrol/agent-control/commit/a0fa5977bdba2080612ac43320de3e786748e865))

- **ui**: UI fixes ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

### Features

- Basic setup for evaluator store flow ([#4](https://github.com/agentcontrol/agent-control/pull/4),
  [`dda9f70`](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))

- Inital set of ui fixes ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Initial setup to support qp in modals + update tests
  ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Observability ui updated ([#7](https://github.com/agentcontrol/agent-control/pull/7),
  [`8e40b57`](https://github.com/agentcontrol/agent-control/commit/8e40b570f97fd9f91a25c57491eec1e0a35f3efd))

- Render controls in the control store, update ui and flow changes
  ([#4](https://github.com/agentcontrol/agent-control/pull/4),
  [`dda9f70`](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))

- Search driven via backend, redirections and make it sync with query param
  ([#4](https://github.com/agentcontrol/agent-control/pull/4),
  [`dda9f70`](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))

- **server**: Add extended time ranges (30d, 180d, 365d)
  ([#6](https://github.com/agentcontrol/agent-control/pull/6),
  [`a0fa597`](https://github.com/agentcontrol/agent-control/commit/a0fa5977bdba2080612ac43320de3e786748e865))

- **server**: Add time-series stats and split API endpoints
  ([#6](https://github.com/agentcontrol/agent-control/pull/6),
  [`a0fa597`](https://github.com/agentcontrol/agent-control/commit/a0fa5977bdba2080612ac43320de3e786748e865))

- **ui**: Control Store Flow Updated ([#4](https://github.com/agentcontrol/agent-control/pull/4),
  [`dda9f70`](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))

### Testing

- **sdk**: Add UUID validation coverage ([#9](https://github.com/agentcontrol/agent-control/pull/9),
  [`5ccdbd0`](https://github.com/agentcontrol/agent-control/commit/5ccdbd04c73b50e86362ca3e4204cb0e84fa1b5c))


## v3.0.0 (2026-01-30)

### Bug Fixes

- Tighten evaluation error handling and preserve control data
  ([`52a1ef8`](https://github.com/agentcontrol/agent-control/commit/52a1ef8127aca382e373ee6b6433a2d527e6e5e2))

- **examples**: Update crew ai example to use evaluator
  ([#93](https://github.com/agentcontrol/agent-control/pull/93),
  [`1c65084`](https://github.com/agentcontrol/agent-control/commit/1c6508434860ed5bb56c622a721197c5a8f7ad4e))

- **sdk**: Fix logging ([#77](https://github.com/agentcontrol/agent-control/pull/77),
  [`b1f078c`](https://github.com/agentcontrol/agent-control/commit/b1f078c52c29ac048a9bcbea09252786e842acbd))

- **sdk**: Plugin to evaluator.. agent_protect to agent_control
  ([#88](https://github.com/agentcontrol/agent-control/pull/88),
  [`fc9b088`](https://github.com/agentcontrol/agent-control/commit/fc9b088fcd091132a1e38deae372b73fc2834beb))

- **ui**: Fix UI and clients for simplified step schema
  ([#75](https://github.com/agentcontrol/agent-control/pull/75),
  [`be2aaf0`](https://github.com/agentcontrol/agent-control/commit/be2aaf0ae43a9051cb60ce3597f089307f731d0a))

### Documentation

- **examples**: Add crew ai example ([#84](https://github.com/agentcontrol/agent-control/pull/84),
  [`1077c3b`](https://github.com/agentcontrol/agent-control/commit/1077c3b9281ece7885383dccf58dbf0e4e70080e))

### Features

- **docs**: Add GitHub badges and CI coverage reporting
  ([#90](https://github.com/agentcontrol/agent-control/pull/90),
  [`be1fa14`](https://github.com/agentcontrol/agent-control/commit/be1fa140e4208993886f0afaef29b4a45fd27253))

- **ui**: Stats dashboard ([#80](https://github.com/agentcontrol/agent-control/pull/80),
  [`4cbb7fe`](https://github.com/agentcontrol/agent-control/commit/4cbb7fee43ed14145815c9fd807b150f19200654))

### Refactoring

- **evaluators**: Rename plugin to evaluator throughout
  ([#81](https://github.com/agentcontrol/agent-control/pull/81),
  [`0134682`](https://github.com/agentcontrol/agent-control/commit/0134682c1d0f167528d7267507dbcf3a1e7b3192))

### Testing

- **server**: Add behavioral coverage for controls, agents - follow up
  ([#95](https://github.com/agentcontrol/agent-control/pull/95),
  [`dfa9c3f`](https://github.com/agentcontrol/agent-control/commit/dfa9c3f2b110c96041893e392b3a11ab02cafcdb))

- **server**: Add behavioral coverage for controls, agents, observability
  ([#91](https://github.com/agentcontrol/agent-control/pull/91),
  [`d5c2301`](https://github.com/agentcontrol/agent-control/commit/d5c2301a8707ad9b4c84400f64695c53505d479a))


## v2.1.0 (2026-01-27)

### Features

- **server**: Add evaluator config store
  ([#78](https://github.com/agentcontrol/agent-control/pull/78),
  [`cc14aa6`](https://github.com/agentcontrol/agent-control/commit/cc14aa68391fd7fd4a187364a0a9a9fe712129fe))


## v2.0.1 (2026-01-26)

### Bug Fixes

- **docs**: Clean up Protect ([#76](https://github.com/agentcontrol/agent-control/pull/76),
  [`99c16fd`](https://github.com/agentcontrol/agent-control/commit/99c16fd8ed6620363f919818ebe4083f1489ba1c))


## v2.0.0 (2026-01-24)

### Features

- **server**: Add observability system for control execution tracking
  ([#44](https://github.com/agentcontrol/agent-control/pull/44),
  [`fd0bddc`](https://github.com/agentcontrol/agent-control/commit/fd0bddce3a9aa53472edb13e1c8fee6305571e98))

### Refactoring

- **models**: Simplify step model and schema
  ([#70](https://github.com/agentcontrol/agent-control/pull/70),
  [`4c1d637`](https://github.com/agentcontrol/agent-control/commit/4c1d6378a4a05edc44f02fa78c1698b9203da81b))


## v1.1.4 (2026-01-23)

### Chores

- **infra**: Rename project from agent-control to agent-control-sdk
  ([#74](https://github.com/agentcontrol/agent-control/pull/74),
  [`7a16463`](https://github.com/agentcontrol/agent-control/commit/7a1646341d4b4fc4edc1ab67a202c14ffb485934))


## v1.1.3 (2026-01-23)

### Chores

- **infra**: Rename sdk to agent-control
  ([#73](https://github.com/agentcontrol/agent-control/pull/73),
  [`2a4c88a`](https://github.com/agentcontrol/agent-control/commit/2a4c88a1d0c69bb71c7b61df7e636b7a8ef0a002))


## v1.1.2 (2026-01-23)

### Chores

- **infra**: Use pypi token for publish ([#72](https://github.com/agentcontrol/agent-control/pull/72),
  [`3f3ef15`](https://github.com/agentcontrol/agent-control/commit/3f3ef154fd22012d38932e3a461b08ce417c4e84))


## v1.1.1 (2026-01-23)

### Chores

- **infra**: Publish models and sdk on release
  ([#71](https://github.com/agentcontrol/agent-control/pull/71),
  [`7fcf53a`](https://github.com/agentcontrol/agent-control/commit/7fcf53a4392752e21f9eba77498bcc9ec2593bce))


## v1.1.0 (2026-01-23)

### Bug Fixes

- **ci**: Add ui scope to PR title validation
  ([#59](https://github.com/agentcontrol/agent-control/pull/59),
  [`e0fdb52`](https://github.com/agentcontrol/agent-control/commit/e0fdb528c201e15bab06668683ee02ef1dde70e8))

- **docs**: Fix Examples for LangGraph ([#64](https://github.com/agentcontrol/agent-control/pull/64),
  [`23b30ae`](https://github.com/agentcontrol/agent-control/commit/23b30ae1ddc5b878d8375b4f39a6617e7a0ae604))

- **docs**: Improve documentation for open source release
  ([#47](https://github.com/agentcontrol/agent-control/pull/47),
  [`9018fb3`](https://github.com/agentcontrol/agent-control/commit/9018fb3c79e385732957bafcf75dcec4f83b958d))

- **docs**: Remove old/unused examples ([#66](https://github.com/agentcontrol/agent-control/pull/66),
  [`f417781`](https://github.com/agentcontrol/agent-control/commit/f4177810579037a6c3f14cc4db59222166ec5209))

- **examples**: Control sets cleanup with signed
  ([#65](https://github.com/agentcontrol/agent-control/pull/65),
  [`af7b5fb`](https://github.com/agentcontrol/agent-control/commit/af7b5fb44fe800a98c617ee70ae258576e146115))

### Chores

- **ui**: Update and add readme & agents md
  ([#60](https://github.com/agentcontrol/agent-control/pull/60),
  [`53d46ec`](https://github.com/agentcontrol/agent-control/commit/53d46ec509d47a0e8da8abc4a060396bf4addffc))

### Features

- **server**: Add prometheus metrics for endpoints
  ([#68](https://github.com/agentcontrol/agent-control/pull/68),
  [`775612c`](https://github.com/agentcontrol/agent-control/commit/775612c2ebe4895760c326bb8e23ee29a5101247))

- **ui**: Add sql, luna2, json control forms and restructure the code
  ([#54](https://github.com/agentcontrol/agent-control/pull/54),
  [`c4c1d4a`](https://github.com/agentcontrol/agent-control/commit/c4c1d4ab53bce9bb9ee77657d4b9dd3152e587cd))

- **ui**: Tests added and some minor ui changes, added error boundaries
  ([#61](https://github.com/agentcontrol/agent-control/pull/61),
  [`009852b`](https://github.com/agentcontrol/agent-control/commit/009852bb678d570d21de82fb1af89eececd2fdc8))


## v1.0.1 (2026-01-17)

### Bug Fixes

- **infra**: Add plugins directory to Dockerfile
  ([#58](https://github.com/agentcontrol/agent-control/pull/58),
  [`171d459`](https://github.com/agentcontrol/agent-control/commit/171d459377aa294087f0af1561345a5e010120cb))


## v1.0.0 (2026-01-17)

- Initial Release
