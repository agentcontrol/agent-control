## [3.6.2](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.6.1...ts-sdk-v3.6.2) (2026-12-14)

### Bug Fixes

* **evaluators:**  SAO-21724 remove legacy protect fallback path in runtime ([#315](https://github.com/agentcontrol/agent-control/issues/315)) ([e2f5685](https://github.com/agentcontrol/agent-control/commit/e2f5685746bdac0ffa716cf6b7407e26daab6ff4))

## [3.6.1](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.6.0...ts-sdk-v3.6.1) (2026-12-10)

### Bug Fixes

* **evaluators:** sao 21954 block external json schema references ([#313](https://github.com/agentcontrol/agent-control/issues/313)) ([86e62bc](https://github.com/agentcontrol/agent-control/commit/86e62bcb074d0acc2a33c485cfb8267c02110913))
* **server:** Validate control-binding targets and runtime token exchange locally [SAO-21395][SAO-21452] ([#308](https://github.com/agentcontrol/agent-control/issues/308)) ([5da8ef1](https://github.com/agentcontrol/agent-control/commit/5da8ef114a8d46037fad038d0fd1d02a8985ec2a))

## [3.6.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.5.0...ts-sdk-v3.6.0) (2026-11-20)

### Features

* **evaluators:** Revert update runtime urls ([#298](https://github.com/agentcontrol/agent-control/issues/298)) ([#306](https://github.com/agentcontrol/agent-control/issues/306)) ([d82f503](https://github.com/agentcontrol/agent-control/commit/d82f503fce6d5020db47ff1c1ddafe12c26bb9f1))

## [3.5.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.4.0...ts-sdk-v3.5.0) (2026-11-20)

### Features

* **evaluators:** add Galileo Decision Models evaluator ([#293](https://github.com/agentcontrol/agent-control/issues/293)) ([c7cd862](https://github.com/agentcontrol/agent-control/commit/c7cd86217332f92abfaa80b934a650e9bc8894f5))
* **evaluators:** update runtime urls ([#298](https://github.com/agentcontrol/agent-control/issues/298)) ([7027bbb](https://github.com/agentcontrol/agent-control/commit/7027bbbb985b2e8e4d912f6d9e40c74e1bc19f1c))

### Bug Fixes

* **evaluators:** use galileo-core Span alias for child spans ([#303](https://github.com/agentcontrol/agent-control/issues/303)) ([a77589b](https://github.com/agentcontrol/agent-control/commit/a77589bfcbecf31e59aa0a8ab970c4ea9c442fad)), closes [#302](https://github.com/agentcontrol/agent-control/issues/302)
* **server:** validate Orbit binding-list targets locally ([#297](https://github.com/agentcontrol/agent-control/issues/297)) ([39140e0](https://github.com/agentcontrol/agent-control/commit/39140e028b5b636fe35654dfd71ef14edec08088))
* **server:** Validate targets before binding authorization [SAO-20817] ([#305](https://github.com/agentcontrol/agent-control/issues/305)) ([ece2edb](https://github.com/agentcontrol/agent-control/commit/ece2edb87bbb2dc84c1902c1a2ff476da150717b))

## [3.4.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.3.0...ts-sdk-v3.4.0) (2026-10-19)

### Features

* **engine:** capture per-control execution duration [SAO-18023] ([#283](https://github.com/agentcontrol/agent-control/issues/283)) ([d1b9d21](https://github.com/agentcontrol/agent-control/commit/d1b9d21f900129a33661f0f1449f989166da27ce))
* **evaluators:** 17516 request payload contract ([#271](https://github.com/agentcontrol/agent-control/issues/271)) ([1f07d7c](https://github.com/agentcontrol/agent-control/commit/1f07d7cee069c5515c384d2fa794dfbaa8fcdce0))
* **evaluators:** Add evaluator for LLM ([#290](https://github.com/agentcontrol/agent-control/issues/290)) ([607a91d](https://github.com/agentcontrol/agent-control/commit/607a91da0cd7fb98ab1f42ede9410f0565591066))
* **evaluators:** add extensions/metadata for additional fields that we want to pass as context to execution of evaluator ([#276](https://github.com/agentcontrol/agent-control/issues/276)) ([4e6b025](https://github.com/agentcontrol/agent-control/commit/4e6b02530559baec320b3f7b25a9fe37969f6202))
* **evaluators:** add shared galileo record factory to convert step to galileo models ([#267](https://github.com/agentcontrol/agent-control/issues/267)) ([bd7d91f](https://github.com/agentcontrol/agent-control/commit/bd7d91fe1bee33bfb27ac686c47d539cfe675d58))
* **evaluators:** put runtime records behind a flag ([#288](https://github.com/agentcontrol/agent-control/issues/288)) ([59b2ec5](https://github.com/agentcontrol/agent-control/commit/59b2ec5fa7f27d1951bf2af8b73cc3f2d543b0f5))
* **evaluators:** send authenticated execution context to runners api ([#278](https://github.com/agentcontrol/agent-control/issues/278)) ([60814a8](https://github.com/agentcontrol/agent-control/commit/60814a8d839cb5c50262e87ff9196e41b6e7d69a))
* **examples:** add TypeSafe Jev evaluator example ([#279](https://github.com/agentcontrol/agent-control/issues/279)) ([095edf0](https://github.com/agentcontrol/agent-control/commit/095edf0321e7c2ed46f16cffcfb66bfcbd79f2ed))
* **sdk:** add Step.children ([#282](https://github.com/agentcontrol/agent-control/issues/282)) ([86fbbfe](https://github.com/agentcontrol/agent-control/commit/86fbbfe42bf95a332c100fa29e3d7056ea7f9ad4))
* **sdk:** add StepRecorder for incremental trace/session Step trees ([#287](https://github.com/agentcontrol/agent-control/issues/287)) ([4f342ed](https://github.com/agentcontrol/agent-control/commit/4f342edc2f58900b977a5a88d009c4e457e26055)), closes [#271](https://github.com/agentcontrol/agent-control/issues/271)
* **server:** Report sanitized diagnostics on upstream 4xx rejections [SAO-17523] ([#270](https://github.com/agentcontrol/agent-control/issues/270)) ([db9c667](https://github.com/agentcontrol/agent-control/commit/db9c6676f058d91b08f761626cdad5113696df92))

### Bug Fixes

* **evaluators:** normalize records with galileo-core ([#277](https://github.com/agentcontrol/agent-control/issues/277)) ([a0d2660](https://github.com/agentcontrol/agent-control/commit/a0d266074c69344abd1d323f5262f9cddfc4a858))
* **sdk:** resolve all condition leaf selectors into control event input ([#269](https://github.com/agentcontrol/agent-control/issues/269)) ([b7a76cf](https://github.com/agentcontrol/agent-control/commit/b7a76cf83d8ba6896dcd735ecd239de267ba381b))
* **server:** annotate SQLAlchemy result rows for 2.1 type inference [SAO-17580] ([#272](https://github.com/agentcontrol/agent-control/issues/272)) ([ad6a257](https://github.com/agentcontrol/agent-control/commit/ad6a257ce9055c384ab6d1278f85ef15fabfbf87)), closes [#268](https://github.com/agentcontrol/agent-control/issues/268)
* **server:** Reject malformed runtime-token target context before authorization [SAO-17522] ([#268](https://github.com/agentcontrol/agent-control/issues/268)) ([364ff45](https://github.com/agentcontrol/agent-control/commit/364ff454d14ebf3e92cb3faaad6d0686ef541b9c))
* **server:** repair Orbit binding ID auth and preserve legacy upstreams [SAO-17527] ([#273](https://github.com/agentcontrol/agent-control/issues/273)) ([06dc211](https://github.com/agentcontrol/agent-control/commit/06dc2117bb299416c1afb4c84a05ca4b580f91de))

## [3.3.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.2.0...ts-sdk-v3.3.0) (2026-09-22)

### Features

* **sdk:** add step_type as input parameter to the control decorator and evaluate_controls function ([#262](https://github.com/agentcontrol/agent-control/issues/262)) ([9d12df0](https://github.com/agentcontrol/agent-control/commit/9d12df09b680f01f34a48d46de0ad81fbd823ab1))

### Bug Fixes

* **sdk:** the 502 in api ([#265](https://github.com/agentcontrol/agent-control/issues/265)) ([806eb68](https://github.com/agentcontrol/agent-control/commit/806eb68b31d0ed17edd5cb6cb4632a04a1a1651f)), closes [#51954](https://github.com/agentcontrol/agent-control/issues/51954)

## [3.2.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.1.0...ts-sdk-v3.2.0) (2026-09-09)

### Features

* **evaluators:** add AgentControl support for Orbit preset SLM scorer invocation ([#259](https://github.com/agentcontrol/agent-control/issues/259)) ([5a29c45](https://github.com/agentcontrol/agent-control/commit/5a29c45df1e4aa11ae7a1ae1b1f54e6219f93eb9)), closes [#1720](https://github.com/agentcontrol/agent-control/issues/1720) [#1720](https://github.com/agentcontrol/agent-control/issues/1720)
* **evaluators:** add defenseclaw evaluator ([#248](https://github.com/agentcontrol/agent-control/issues/248)) ([2274ca8](https://github.com/agentcontrol/agent-control/commit/2274ca8980e07f1f071b144b46ce67a1e36f16b9))
* **evaluators:** new api from runners-api ([#242](https://github.com/agentcontrol/agent-control/issues/242)) ([b38bf08](https://github.com/agentcontrol/agent-control/commit/b38bf08e343ae11cee37ccc543deb05dcd862eaf))
* **sdk:** add optional traceprovider parameter ([#260](https://github.com/agentcontrol/agent-control/issues/260)) ([c22fb91](https://github.com/agentcontrol/agent-control/commit/c22fb911d63b36354a8f3138a95ada7dcde5cb9f))
* **sdk:** add out of the box controls - part 1 ([#246](https://github.com/agentcontrol/agent-control/issues/246)) ([45dea6d](https://github.com/agentcontrol/agent-control/commit/45dea6d965a92cffd32bea13567c10aac946c962))
* **server:** configurable runtime-token header to avoid gateway Authorization collision [HYBIM-866] ([#258](https://github.com/agentcontrol/agent-control/issues/258)) ([e6c00b2](https://github.com/agentcontrol/agent-control/commit/e6c00b2991ac37909df2f7f375b15a2ea03ec520)), closes [#253](https://github.com/agentcontrol/agent-control/issues/253)
* **server:** support optionally disabling uvicorn access logs ([#255](https://github.com/agentcontrol/agent-control/issues/255)) ([57129fd](https://github.com/agentcontrol/agent-control/commit/57129fd0ed3de65793e55aaa070e945d15e11686)), closes [#254](https://github.com/agentcontrol/agent-control/issues/254)

### Bug Fixes

* **evaluators:** use SQLGlot native extra without direct sqlglotc pin ([#243](https://github.com/agentcontrol/agent-control/issues/243)) ([6884ce9](https://github.com/agentcontrol/agent-control/commit/6884ce9c16f85763f029ffba99867993548fc2ae))

## [3.1.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v3.0.0...ts-sdk-v3.1.0) (2026-06-17)

### Features

* **engine:** add evaluation runtime tuning ([#239](https://github.com/agentcontrol/agent-control/issues/239)) ([2f1e5fe](https://github.com/agentcontrol/agent-control/commit/2f1e5fe28bd0bde7bb7b6f32aa6d1dc196eeb89e))
* **server:** bound database connection pool ([#236](https://github.com/agentcontrol/agent-control/issues/236)) ([80aea8f](https://github.com/agentcontrol/agent-control/commit/80aea8f4675b3d0677bbcbbfe3c657640a40a761))

### Bug Fixes

* **evaluators:** configure Luna scorer API URL ([#237](https://github.com/agentcontrol/agent-control/issues/237)) ([fc516f0](https://github.com/agentcontrol/agent-control/commit/fc516f05dc8fbb71a35db2831e617e0a222e5f87))
* **server:** use plain psycopg with OS libpq ([#241](https://github.com/agentcontrol/agent-control/issues/241)) ([45a33a5](https://github.com/agentcontrol/agent-control/commit/45a33a5528cdf480bb0510488fd9312f38760d5e))

## [3.0.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v2.6.0...ts-sdk-v3.0.0) (2026-06-05)

### ⚠ BREAKING CHANGES

* **evaluators:** remove Luna2 evaluator (#234)

### Bug Fixes

* **evaluators:** remove Luna2 evaluator ([#234](https://github.com/agentcontrol/agent-control/issues/234)) ([ccc4fc6](https://github.com/agentcontrol/agent-control/commit/ccc4fc6d4dc3228169d9db0178d14596349739f1))
* **server:** harden auth upstream connection handling ([#235](https://github.com/agentcontrol/agent-control/issues/235)) ([16d0115](https://github.com/agentcontrol/agent-control/commit/16d0115a53289d34b92952210abe7b704ac9b10b))

## [2.6.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v2.5.0...ts-sdk-v2.6.0) (2026-05-28)

### Features

* **evaluators:** add new lluna client ([#213](https://github.com/agentcontrol/agent-control/issues/213)) ([f65beb9](https://github.com/agentcontrol/agent-control/commit/f65beb9d14dca8248c35a620d47af3298f1fe5e7))
* **sdk:** add otel support ([#177](https://github.com/agentcontrol/agent-control/issues/177)) ([9530368](https://github.com/agentcontrol/agent-control/commit/9530368ff7d609106db600715724ba9ee1dbcaff))
* **sdk:** add runtime token auth ([#215](https://github.com/agentcontrol/agent-control/issues/215)) ([6cc0f38](https://github.com/agentcontrol/agent-control/commit/6cc0f38b89e3870f44aa46e508e29431f8713e0d))
* **server:** add control clone-and-bind endpoint ([#229](https://github.com/agentcontrol/agent-control/issues/229)) ([1728bf9](https://github.com/agentcontrol/agent-control/commit/1728bf9a89d76cdb19732c3b87ce2c9a4382df4e))
* **server:** add runtime auth and namespace scoping ([#214](https://github.com/agentcontrol/agent-control/issues/214)) ([56e44fe](https://github.com/agentcontrol/agent-control/commit/56e44fe4cfd2e2952ced5e8428c271082c34a09e))
* **server:** allow host-owned logging setup ([#227](https://github.com/agentcontrol/agent-control/issues/227)) ([c0fd159](https://github.com/agentcontrol/agent-control/commit/c0fd15903b0219973c910a1d301b60ed477ffcac))
* **server:** bundle migrations in wheel and add agent-control-migrate ([#209](https://github.com/agentcontrol/agent-control/issues/209)) ([8c5c35e](https://github.com/agentcontrol/agent-control/commit/8c5c35ecbdc6b8d0fa98c8b7d3596a54ece022ad))
* **server:** migrate controls routes to auth framework ([#212](https://github.com/agentcontrol/agent-control/issues/212)) ([764bd4b](https://github.com/agentcontrol/agent-control/commit/764bd4bc765c87b4c3027ba99531cdbccade39fb))

### Bug Fixes

* **examples:** declare local SDK workspace deps ([#222](https://github.com/agentcontrol/agent-control/issues/222)) ([d22aa1d](https://github.com/agentcontrol/agent-control/commit/d22aa1d6e25330455cbdb09b150bf51b9ff59158))
* **sdk:**  Get trace context from provider ([#211](https://github.com/agentcontrol/agent-control/issues/211)) ([1efe30f](https://github.com/agentcontrol/agent-control/commit/1efe30f8a62800575c87b3c8459f9a93e46532a2))
* **sdk-ts:** normalize generated client ([#231](https://github.com/agentcontrol/agent-control/issues/231)) ([1c097d2](https://github.com/agentcontrol/agent-control/commit/1c097d224f3dad4eda1e6fe3e8bed828d8e4f7e8))
* **server:** make observability migration retry-safe ([#226](https://github.com/agentcontrol/agent-control/issues/226)) ([b9dd00d](https://github.com/agentcontrol/agent-control/commit/b9dd00d5e5a5c4223c5b19fcfff69b3d9d084b80))
* **server:** prevent migration lock transactions ([#224](https://github.com/agentcontrol/agent-control/issues/224)) ([e65a2f4](https://github.com/agentcontrol/agent-control/commit/e65a2f46b91ca3ed05e2f233488823860ae037db))
* **server:** scope auth upstream CA to HTTP provider ([#232](https://github.com/agentcontrol/agent-control/issues/232)) ([7a0ce21](https://github.com/agentcontrol/agent-control/commit/7a0ce21249e65f2d4c8064eeee828147db7451c4))
* **ui:** fix editing of controls in the UI ([#218](https://github.com/agentcontrol/agent-control/issues/218)) ([981e33d](https://github.com/agentcontrol/agent-control/commit/981e33d40f2ffc31dc9454b433a5b9aeae1ec4a9)), closes [#Risk](https://github.com/agentcontrol/agent-control/issues/Risk)

## [2.5.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v2.4.0...ts-sdk-v2.5.0) (2026-05-02)

### Features

* **sdk-ts:** expose debug logger option ([66aba97](https://github.com/agentcontrol/agent-control/commit/66aba97435dc2e4cdbcd43f37957384811c61ad1))
* **sdk:** add config driven sink selection ([#176](https://github.com/agentcontrol/agent-control/issues/176)) ([64c169f](https://github.com/agentcontrol/agent-control/commit/64c169f15c0506043a76cd80fdc057bb3798fb32))
* **server:** namespace scoping and control bindings ([#203](https://github.com/agentcontrol/agent-control/issues/203)) ([15ed4fd](https://github.com/agentcontrol/agent-control/commit/15ed4fd2bb90bba58c954bb1fc573639efdc30ef))
* **server:** pluggable request-auth framework (management + runtime) ([#204](https://github.com/agentcontrol/agent-control/issues/204)) ([fae0ad3](https://github.com/agentcontrol/agent-control/commit/fae0ad31dd53f75a8a332ad887c5ac63f2b847d9)), closes [#203](https://github.com/agentcontrol/agent-control/issues/203)

### Bug Fixes

* **server:** add httpx to runtime dependencies ([#205](https://github.com/agentcontrol/agent-control/issues/205)) ([b4dff6f](https://github.com/agentcontrol/agent-control/commit/b4dff6f08d6cc35879b119c3d4218676253f22ae))

## [2.4.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v2.3.0...ts-sdk-v2.4.0) (2026-04-22)

### Features

* **evaluators:** add built-in budget evaluator for per-agent cost tracking ([#144](https://github.com/agentcontrol/agent-control/issues/144)) ([d4ce113](https://github.com/agentcontrol/agent-control/commit/d4ce113488c42e47cbba9364f47a2905e4cc5b35)), closes [#130](https://github.com/agentcontrol/agent-control/issues/130)
* **sdk:** add external sink ([#175](https://github.com/agentcontrol/agent-control/issues/175)) ([45f3645](https://github.com/agentcontrol/agent-control/commit/45f3645ae3a7815d2c59cfa6629f7d65906d093b))
* **server:** Align condition and template depth limits ([#166](https://github.com/agentcontrol/agent-control/issues/166)) ([03f402e](https://github.com/agentcontrol/agent-control/commit/03f402e4ddf36697579f2e6a4d4a9d279cb39ce1))
* **server:** Phase 0: add control version history and soft-delete unusable legacy controls ([#172](https://github.com/agentcontrol/agent-control/issues/172)) ([e5b2b33](https://github.com/agentcontrol/agent-control/commit/e5b2b33ce86cdfbd395d5ee03652ba4baabe23a2))

### Bug Fixes

* **examples:** fix crewai examples ([#179](https://github.com/agentcontrol/agent-control/issues/179)) ([9004ea3](https://github.com/agentcontrol/agent-control/commit/9004ea3a7ac15c28dc1dcae83f6758df33be2627))

## [2.3.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v2.2.0...ts-sdk-v2.3.0) (2026-04-19)

### Features

* **server:** refactor server ingestion to sink ([#165](https://github.com/agentcontrol/agent-control/issues/165)) ([6791d73](https://github.com/agentcontrol/agent-control/commit/6791d738868eb80e52fa9a04e3d9a1c8dc835fec))

### Bug Fixes

* **docker:** use 5432 for agent control server pg connection" ([c464e50](https://github.com/agentcontrol/agent-control/commit/c464e500d45a9dc7df072697d41126e73757001a))

## [2.2.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v2.1.0...ts-sdk-v2.2.0) (2026-04-07)

### Features

* **evaluators:** add starts_with/ends_with mode to list evaluator ([#154](https://github.com/agentcontrol/agent-control/issues/154)) ([bf1f7d7](https://github.com/agentcontrol/agent-control/commit/bf1f7d7cf271a231a165699d44f726467b49bd50))
* **sdk:** [Enterprise Integration]: Add provider agnostic traceing ([#145](https://github.com/agentcontrol/agent-control/issues/145)) ([f1ca27c](https://github.com/agentcontrol/agent-control/commit/f1ca27ccac5f6666f997c876598ef1bcbbae0b6d))
* **sdk:** Add telemetry package to support sinks ([#164](https://github.com/agentcontrol/agent-control/issues/164)) ([2186ba1](https://github.com/agentcontrol/agent-control/commit/2186ba18bfd7f61d96d2af455f34a29addc7b125))
* **sdk:** default merge events in SDK ([#155](https://github.com/agentcontrol/agent-control/issues/155)) ([5984a60](https://github.com/agentcontrol/agent-control/commit/5984a6065ebf63c638ab9249b15b20bdc43464cf))
* **server,sdk, ui:** Control Templates ([#158](https://github.com/agentcontrol/agent-control/issues/158)) ([78bb538](https://github.com/agentcontrol/agent-control/commit/78bb5381c7b33a400a79310a4070feb2ca959752))
* **server:** Override PG password in dockerfile ([#148](https://github.com/agentcontrol/agent-control/issues/148)) ([5d70c7d](https://github.com/agentcontrol/agent-control/commit/5d70c7dc756e3dc99ec7f0a3703039add8792ad8))
* **server:** Remove container name for dev postgres ([92b2d13](https://github.com/agentcontrol/agent-control/commit/92b2d1374fc5fc57c3708b16c1bd7f85c5efe4f1))
* **server:** Start local dev pg under docker compose project endign with dev ([88bee63](https://github.com/agentcontrol/agent-control/commit/88bee63d0a6901fed100d31223c70c553c50b036))
* **ui, server:** Intuitive JSON editing for Controls ([#151](https://github.com/agentcontrol/agent-control/issues/151)) ([8c23cef](https://github.com/agentcontrol/agent-control/commit/8c23cef2e8cf53d583c9b2425d6576a321061e57))
* **ui:** add full control JSON editing and create-from-JSON ([#147](https://github.com/agentcontrol/agent-control/issues/147)) ([e685ed0](https://github.com/agentcontrol/agent-control/commit/e685ed0cf21325b637647a4b61ac0b0c31fbb539))

### Bug Fixes

* **docs:** add explicit shutdown to quickstart example ([#149](https://github.com/agentcontrol/agent-control/issues/149)) ([b76014f](https://github.com/agentcontrol/agent-control/commit/b76014f1132218448b93169b3c6350f62bac49ac))
* **sdk:** use sync shutdown flush fallback ([#150](https://github.com/agentcontrol/agent-control/issues/150)) ([90265ba](https://github.com/agentcontrol/agent-control/commit/90265ba79132d8a8669f92948cf73568eb38fd5a))
* **server:**  remove unused evaluator config store ([#152](https://github.com/agentcontrol/agent-control/issues/152)) ([dea2873](https://github.com/agentcontrol/agent-control/commit/dea2873241004c9398909609d4b665808270290e))
* **server:** Omit null fields in control JSON editor ([#157](https://github.com/agentcontrol/agent-control/issues/157)) ([0aa2f3c](https://github.com/agentcontrol/agent-control/commit/0aa2f3c83fa8b74947a516025995ba1c49855e4e))
* **server:** Update docker-compose.dev.yml to use different container name ([14d4c87](https://github.com/agentcontrol/agent-control/commit/14d4c87130bbfceac0576b383abbd67fd3b63ac2))
* **ui:** improve edit control ux, no layout shift, consistent spacing ([#122](https://github.com/agentcontrol/agent-control/issues/122)) ([76d67b9](https://github.com/agentcontrol/agent-control/commit/76d67b9c99ff34497ccd38ec3b7a78f9c09f41d4))

## [2.1.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v2.0.0...ts-sdk-v2.1.0) (2026-03-20)

### Features

* **examples:** Feat/crewai examples expansion port ([#142](https://github.com/agentcontrol/agent-control/issues/142)) ([905e83b](https://github.com/agentcontrol/agent-control/commit/905e83b8252e71b2449a156f73c9d97576c017b1))

### Bug Fixes

* **server:** require control data on create ([#139](https://github.com/agentcontrol/agent-control/issues/139)) ([3e4935b](https://github.com/agentcontrol/agent-control/commit/3e4935b1efadfa542b061543e1ed3d2070236740)), closes [#138](https://github.com/agentcontrol/agent-control/issues/138)
* **server:** separate compose host port overrides from runtime ports ([#137](https://github.com/agentcontrol/agent-control/issues/137)) ([da05f98](https://github.com/agentcontrol/agent-control/commit/da05f98f39703a8119861daa72fcf57d30f795f6))

## [2.0.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v1.1.0...ts-sdk-v2.0.0) (2026-03-18)

### ⚠ BREAKING CHANGES

* **server:** implement recursive control condition trees (#115)

### Features

* **docs:** simplify main README quick start v2 ([#100](https://github.com/agentcontrol/agent-control/issues/100)) ([7701c65](https://github.com/agentcontrol/agent-control/commit/7701c65a49ad2a927b965122224e286784feb554))
* **docs:** Update README.md to accurately mention Strands Agents SDK ([#105](https://github.com/agentcontrol/agent-control/issues/105)) ([84dfa57](https://github.com/agentcontrol/agent-control/commit/84dfa57edd0020da147942e06bff065384bdcead))
* **evaluators:** add Cisco AI Defense evaluator and examples ([#60](https://github.com/agentcontrol/agent-control/issues/60)) ([52e2416](https://github.com/agentcontrol/agent-control/commit/52e241657103f90ba4a6a54fefd68836db36fd16))
* **sdk:** add Google ADK framework integration ([#83](https://github.com/agentcontrol/agent-control/issues/83)) ([f2b53ee](https://github.com/agentcontrol/agent-control/commit/f2b53eeb115bd9f178b00728604ec9f90211e283))
* **server:** implement recursive control condition trees ([#115](https://github.com/agentcontrol/agent-control/issues/115)) ([2ff4c12](https://github.com/agentcontrol/agent-control/commit/2ff4c121723c1a304fecfd2e179e4b6f4c71af2b))

### Bug Fixes

* **docs:** clarify README quickstart flow ([#119](https://github.com/agentcontrol/agent-control/issues/119)) ([317c626](https://github.com/agentcontrol/agent-control/commit/317c6267812f4887bad8ca8742365c235809f60d))
* **docs:** cleanup readme ([#66](https://github.com/agentcontrol/agent-control/issues/66)) ([eca0d6b](https://github.com/agentcontrol/agent-control/commit/eca0d6b621f29f61cb6a87d04aae95f6e51ec454))
* **docs:** promote Google ADK plugin in README ([#99](https://github.com/agentcontrol/agent-control/issues/99)) ([f038aa4](https://github.com/agentcontrol/agent-control/commit/f038aa4cc048e331f59fa4bcc6df0c266f14953e))
* **evaluators:** address Cisco AI Defense review issues ([#103](https://github.com/agentcontrol/agent-control/issues/103)) ([81da81b](https://github.com/agentcontrol/agent-control/commit/81da81bdab5b1a8d3ca4904b8cd9e4ed4843a5ba))
* **examples:** shut down SDK in short-lived demos ([#85](https://github.com/agentcontrol/agent-control/issues/85)) ([df43264](https://github.com/agentcontrol/agent-control/commit/df432644ac14d27d10442779532ed98a0263ea88))
* **sdk:** fail closed on post-hook evaluation errors ([#114](https://github.com/agentcontrol/agent-control/issues/114)) ([67f8fc1](https://github.com/agentcontrol/agent-control/commit/67f8fc1a3dd81d7516f8961a2af7372bfd137681)), closes [#112](https://github.com/agentcontrol/agent-control/issues/112)
* **sdk:** skip evaluation when no controls apply ([#124](https://github.com/agentcontrol/agent-control/issues/124)) ([d2cd9f9](https://github.com/agentcontrol/agent-control/commit/d2cd9f9aaa8a20df79e6b2bdd9a20263f510946e))
* **server:** escape ILIKE pattern in evaluator-configs list endpoint ([#108](https://github.com/agentcontrol/agent-control/issues/108)) ([cb6e89f](https://github.com/agentcontrol/agent-control/commit/cb6e89f134bd8cea944bbb99419b3d4a26f98d50))
* **server:** reject empty string list evaluator values ([#121](https://github.com/agentcontrol/agent-control/issues/121)) ([2c55d27](https://github.com/agentcontrol/agent-control/commit/2c55d27fc4e1b2b3235a2b672226e77f3365c1bf))
* **server:** revert unwanted changes in server config ([#117](https://github.com/agentcontrol/agent-control/issues/117)) ([d92e168](https://github.com/agentcontrol/agent-control/commit/d92e168fe1c771f7f9824dc29d8d4b1a71501d8e))
* **ui:** create flow - name trimming issue ([#93](https://github.com/agentcontrol/agent-control/issues/93)) ([1a9759d](https://github.com/agentcontrol/agent-control/commit/1a9759d0b187cf5ac3e846a61cb5b82ec9d5e2e0))

## [1.1.0](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v1.0.1...ts-sdk-v1.1.0) (2026-03-11)

### Features

* **examples:** add Google ADK Agent Control examples ([#69](https://github.com/agentcontrol/agent-control/issues/69)) ([4b83542](https://github.com/agentcontrol/agent-control/commit/4b83542e7885cda7dd28dff86fe107dc1af7911d))
* **infra:** publish UI image and add compose UI service ([#57](https://github.com/agentcontrol/agent-control/issues/57)) ([207c1af](https://github.com/agentcontrol/agent-control/commit/207c1af3dec13b931abd1d9d2fcaa66ecbb2dc72))
* **sdk:** 57143 strands extra ([#59](https://github.com/agentcontrol/agent-control/issues/59)) ([97f2518](https://github.com/agentcontrol/agent-control/commit/97f25181ea4f36486cec4d195d074ccc3e077529))
* **sdk:** add shutdown() and ashutdown() lifecycle API ([#70](https://github.com/agentcontrol/agent-control/issues/70)) ([9e29d86](https://github.com/agentcontrol/agent-control/commit/9e29d86cfae837954dfabd3f9984a30d4e1b1d93))
* **sdk:** migrate strands integration to be a plugin ([#74](https://github.com/agentcontrol/agent-control/issues/74)) ([897ece3](https://github.com/agentcontrol/agent-control/commit/897ece36602943213f4423f41c5d353c46cd7d8f))
* **server:** enforce admin-only control-plane mutations ([#62](https://github.com/agentcontrol/agent-control/issues/62)) ([579407f](https://github.com/agentcontrol/agent-control/commit/579407f3f1cfb5bfcbaef9f2d0496e47634c3c3b)), closes [#61](https://github.com/agentcontrol/agent-control/issues/61)
* **ui:** serve exported Agent Control UI from the FastAPI server ([#71](https://github.com/agentcontrol/agent-control/issues/71)) ([c140198](https://github.com/agentcontrol/agent-control/commit/c1401985b65cfab3b77fc91cbdf494cc665c858f))

### Bug Fixes

* **docs:** add centered logo, header, and badges to README ([#92](https://github.com/agentcontrol/agent-control/issues/92)) ([39c3cbf](https://github.com/agentcontrol/agent-control/commit/39c3cbf02dc84770284463d3e8c755e2b511306c))
* **docs:** Test all examples ([#16](https://github.com/agentcontrol/agent-control/issues/16)) ([39e95c2](https://github.com/agentcontrol/agent-control/commit/39e95c20dff4275fae9a44f305b0d1b354b3f24e))
* **evaluators:** migrate sqlglot rs extra to sqlglot c ([#86](https://github.com/agentcontrol/agent-control/issues/86)) ([5e3e48c](https://github.com/agentcontrol/agent-control/commit/5e3e48cb67b80e6035c074fba6e42cc652194813))
* **infra:** fix docker compose to make ui work ([#82](https://github.com/agentcontrol/agent-control/issues/82)) ([5edbb6b](https://github.com/agentcontrol/agent-control/commit/5edbb6b89801a8d4a9c333f5de93081a9ce0c593))
* **infra:** Remove UI service from docker-compose.yml ([#91](https://github.com/agentcontrol/agent-control/issues/91)) ([330ef55](https://github.com/agentcontrol/agent-control/commit/330ef55b5e369a647476ead4456b1331c6e683c9))
* **sdk): Revert "fix(sdk:** bundle evaluators in sdk wheel" ([#90](https://github.com/agentcontrol/agent-control/issues/90)) ([b516ea6](https://github.com/agentcontrol/agent-control/commit/b516ea6375257b2116dc68f5974ffd833fd0f783)), closes [agentcontrol/agent-control#89](https://github.com/agentcontrol/agent-control/issues/89)
* **sdk:** bundle evaluators in sdk wheel ([#89](https://github.com/agentcontrol/agent-control/issues/89)) ([ea5889a](https://github.com/agentcontrol/agent-control/commit/ea5889a1de5cd79b7b4fd59b2a914ffb7294c158))
* **sdk:** fix observability events not reaching the server ([#63](https://github.com/agentcontrol/agent-control/issues/63)) ([70016db](https://github.com/agentcontrol/agent-control/commit/70016db3089b65a970d81f16b2ef01556857ce2e))
* **ui:** name update being saved now ([#87](https://github.com/agentcontrol/agent-control/issues/87)) ([919672d](https://github.com/agentcontrol/agent-control/commit/919672dc882df4f68cc54bbea08094ee0bf0d7dd))
* **ui:** Step name not getting saved ([#68](https://github.com/agentcontrol/agent-control/issues/68)) ([13abef9](https://github.com/agentcontrol/agent-control/commit/13abef990a6cff0b6cd4c705651a9d12f87de517))

## [1.0.1](https://github.com/agentcontrol/agent-control/compare/ts-sdk-v1.0.0...ts-sdk-v1.0.1) (2026-03-04)

### Bug Fixes

* **ci:** disable npm provenance for private TS SDK release ([#56](https://github.com/agentcontrol/agent-control/issues/56)) ([ccb809f](https://github.com/agentcontrol/agent-control/commit/ccb809f5f0f43ae10f7cc2c76b770352c49a4377))

## 1.0.0 (2026-03-04)

### ⚠ BREAKING CHANGES

* **server:** Feature/56688 fix image bug (#48)
* **sdk:** a bug in docker file (#46)
* **server:** Feature/56688 fix docker and create bash (#45)
* **evaluators:** Evaluator reorganization with new package structure

Package Structure:
- agent-control-evaluators (v3.0.0): core + regex, list, json, sql
- agent-control-evaluator-galileo (v3.0.0): Luna2 evaluator

Key Changes:
- Entry points for evaluator discovery (agent_control.evaluators)
- Dot notation for external evaluators (galileo.luna2 not galileo/luna2)
- Dynamic __version__ via importlib.metadata
- Server uses evaluators as runtime dep (no longer vendored)
- Release workflow publishes both packages to PyPI

Bug Fixes:
- JSON evaluator: field_constraints/field_patterns in extra-fields allow-list
- SQL evaluator: LIMIT/OFFSET bypass fix

Migration:
- Import: agent_control_evaluator_galileo.luna2 (not agent_control_evaluators.galileo_luna2)
- DB: UPDATE controls SET evaluator.name replace('/', '.')
* **server:** add time-series stats and split API endpoints (#6)
* **evaluators:** rename plugin to evaluator throughout  (#81)
* **models:** simplify step model and schema (#70)

### Features

* Add plugin auto-discovery via Python entry points ([#49](https://github.com/agentcontrol/agent-control/issues/49)) ([1521182](https://github.com/agentcontrol/agent-control/commit/1521182c3adbad9cd160c465bdc8fc7ebb6e14ae))
* **docs:** add GitHub badges and CI coverage reporting ([#90](https://github.com/agentcontrol/agent-control/issues/90)) ([be1fa14](https://github.com/agentcontrol/agent-control/commit/be1fa140e4208993886f0afaef29b4a45fd27253))
* **evaluators:** add required_column_values for multi-tenant SQL validation ([#30](https://github.com/agentcontrol/agent-control/issues/30)) ([532386c](https://github.com/agentcontrol/agent-control/commit/532386cb933e5d3f07c0939f41701500ef4f4007))
* **sdk-ts:** automate semantic-release for npm publishing ([#52](https://github.com/agentcontrol/agent-control/issues/52)) ([2b43958](https://github.com/agentcontrol/agent-control/commit/2b43958b6b2e850a044869f6f417194e1cb79d43))
* **sdk:** Add PyPI packaging with semantic release ([#52](https://github.com/agentcontrol/agent-control/issues/52)) ([7c24f7f](https://github.com/agentcontrol/agent-control/commit/7c24f7f1ceee94b31098b3e3dd5ada1c16aa0f68))
* **sdk:** Auto-populate init() steps from [@control](https://github.com/control)() decorators ([#23](https://github.com/agentcontrol/agent-control/issues/23)) ([dc0f2a4](https://github.com/agentcontrol/agent-control/commit/dc0f2a4061143a8e6de6a4a35677d229f14d03f9))
* **sdk:** export ControlScope, ControlMatch, and EvaluatorResult models ([#18](https://github.com/agentcontrol/agent-control/issues/18)) ([0d49cad](https://github.com/agentcontrol/agent-control/commit/0d49cad9da5c9e76c32d652fadbc69cec698a611))
* **sdk:** Get Agent Controls from SDK Init ([#15](https://github.com/agentcontrol/agent-control/issues/15)) ([a485f93](https://github.com/agentcontrol/agent-control/commit/a485f93e15e49ddb975dee4bf4e24dfa3310d976))
* **sdk:** Refresh controls in a background loop ([#43](https://github.com/agentcontrol/agent-control/issues/43)) ([03f826d](https://github.com/agentcontrol/agent-control/commit/03f826d3e02f844d81c1a70ae4ea621a1788f9c7))
* **sdk:** ship TypeScript SDK with deterministic method naming ([#32](https://github.com/agentcontrol/agent-control/issues/32)) ([a76e9b0](https://github.com/agentcontrol/agent-control/commit/a76e9b005a99b3d23eca9d77e498c3c6f0476559))
* **server:** add evaluator config store ([#78](https://github.com/agentcontrol/agent-control/issues/78)) ([cc14aa6](https://github.com/agentcontrol/agent-control/commit/cc14aa68391fd7fd4a187364a0a9a9fe712129fe))
* **server:** add initAgent conflict_mode overwrite mode with SDK defaults ([#40](https://github.com/agentcontrol/agent-control/issues/40)) ([f3ed2b8](https://github.com/agentcontrol/agent-control/commit/f3ed2b8a3207ff8fca324e0d01bdc33d768ce137))
* **server:** Add observability system for control execution tracking ([#44](https://github.com/agentcontrol/agent-control/issues/44)) ([fd0bddc](https://github.com/agentcontrol/agent-control/commit/fd0bddce3a9aa53472edb13e1c8fee6305571e98))
* **server:** add prometheus metrics for endpoints ([#68](https://github.com/agentcontrol/agent-control/issues/68)) ([775612c](https://github.com/agentcontrol/agent-control/commit/775612c2ebe4895760c326bb8e23ee29a5101247))
* **server:** add time-series stats and split API endpoints ([#6](https://github.com/agentcontrol/agent-control/issues/6)) ([a0fa597](https://github.com/agentcontrol/agent-control/commit/a0fa5977bdba2080612ac43320de3e786748e865))
* **server:** hard-cut migrate to remove agent UUID ([#44](https://github.com/agentcontrol/agent-control/issues/44)) ([ee322c9](https://github.com/agentcontrol/agent-control/commit/ee322c93eb91f69a04895685176e4977bac21c15))
* **server:** Optional Policy and many to many relationships ([#41](https://github.com/agentcontrol/agent-control/issues/41)) ([1a62746](https://github.com/agentcontrol/agent-control/commit/1a627465a9266c6176f391e8f84f10304ba6a472))
* **ui:** add sql, luna2, json control forms and restructure the code ([#54](https://github.com/agentcontrol/agent-control/issues/54)) ([c4c1d4a](https://github.com/agentcontrol/agent-control/commit/c4c1d4ab53bce9bb9ee77657d4b9dd3152e587cd))
* **ui:** allow to delete control ([#39](https://github.com/agentcontrol/agent-control/issues/39)) ([7dc4ca3](https://github.com/agentcontrol/agent-control/commit/7dc4ca3e3d6b38c7cacfdabca18b28a0ed310b58))
* **ui:** Control Store Flow Updated ([#4](https://github.com/agentcontrol/agent-control/issues/4)) ([dda9f70](https://github.com/agentcontrol/agent-control/commit/dda9f70eb7b6e2bfa991ed71b270251ab51d3c9d))
* **ui:** stats dashboard ([#80](https://github.com/agentcontrol/agent-control/issues/80)) ([4cbb7fe](https://github.com/agentcontrol/agent-control/commit/4cbb7fee43ed14145815c9fd807b150f19200654))
* **ui:** Steps dropdown rendered based on api return values ([#36](https://github.com/agentcontrol/agent-control/issues/36)) ([a2aca43](https://github.com/agentcontrol/agent-control/commit/a2aca43979d6089969408c3ee29f53a749b5cf1c))
* **ui:** tests added and some minor ui changes, added error boundaries ([#61](https://github.com/agentcontrol/agent-control/issues/61)) ([009852b](https://github.com/agentcontrol/agent-control/commit/009852bb678d570d21de82fb1af89eececd2fdc8))
* **ui:** update agent control icon and favicon ([#42](https://github.com/agentcontrol/agent-control/issues/42)) ([19af8fa](https://github.com/agentcontrol/agent-control/commit/19af8faf26d5fb3dd895500f63108351cb77164b))

### Bug Fixes

* **ci:** Add ui scope to PR title validation ([#59](https://github.com/agentcontrol/agent-control/issues/59)) ([e0fdb52](https://github.com/agentcontrol/agent-control/commit/e0fdb528c201e15bab06668683ee02ef1dde70e8))
* **ci:** correct galileo contrib path in release build script ([#51](https://github.com/agentcontrol/agent-control/issues/51)) ([2de6013](https://github.com/agentcontrol/agent-control/commit/2de601338314b881f59847a5244b4226c74239f6))
* **ci:** Enable pr title on prs ([#56](https://github.com/agentcontrol/agent-control/issues/56)) ([3d8b5fe](https://github.com/agentcontrol/agent-control/commit/3d8b5fe8c21f1ffd7fd6f6bf4d4f4eaebbad9106))
* **ci:** Fix release ([#11](https://github.com/agentcontrol/agent-control/issues/11)) ([9dd3dd7](https://github.com/agentcontrol/agent-control/commit/9dd3dd795227f1d1db62e5ce2e8b336fe1c909f1))
* **ci:** Use galileo-automation bot for releases ([#57](https://github.com/agentcontrol/agent-control/issues/57)) ([bc8eea0](https://github.com/agentcontrol/agent-control/commit/bc8eea088c7e347daf8bc34eee528129ddb61d7f))
* **docs:** Add Example for Evaluator Extension ([#3](https://github.com/agentcontrol/agent-control/issues/3)) ([c2a70b3](https://github.com/agentcontrol/agent-control/commit/c2a70b335fb55481ad63b367ca87ba46de085343))
* **docs:** add setup script ([#49](https://github.com/agentcontrol/agent-control/issues/49)) ([7a212c3](https://github.com/agentcontrol/agent-control/commit/7a212c3d182ba3e07e56b0131957315b788f553a))
* **docs:** Clean up Protect  ([#76](https://github.com/agentcontrol/agent-control/issues/76)) ([99c16fd](https://github.com/agentcontrol/agent-control/commit/99c16fd8ed6620363f919818ebe4083f1489ba1c))
* **docs:** Fix Examples for LangGraph ([#64](https://github.com/agentcontrol/agent-control/issues/64)) ([23b30ae](https://github.com/agentcontrol/agent-control/commit/23b30ae1ddc5b878d8375b4f39a6617e7a0ae604))
* **docs:** Improve documentation for open source release ([#47](https://github.com/agentcontrol/agent-control/issues/47)) ([9018fb3](https://github.com/agentcontrol/agent-control/commit/9018fb3c79e385732957bafcf75dcec4f83b958d))
* **docs:** Remove old/unused examples ([#66](https://github.com/agentcontrol/agent-control/issues/66)) ([f417781](https://github.com/agentcontrol/agent-control/commit/f4177810579037a6c3f14cc4db59222166ec5209))
* **docs:** Update Contributing Guide ([#8](https://github.com/agentcontrol/agent-control/issues/8)) ([10b34c8](https://github.com/agentcontrol/agent-control/commit/10b34c8bd4a3502b7844bc6daded4a08fde50442))
* **docs:** Update readme  ([#37](https://github.com/agentcontrol/agent-control/issues/37)) ([7531d83](https://github.com/agentcontrol/agent-control/commit/7531d8309d4755d9ceddf4a2d840c147b36a6e14))
* **docs:** Update README ([#2](https://github.com/agentcontrol/agent-control/issues/2)) ([379bb15](https://github.com/agentcontrol/agent-control/commit/379bb158700b93aa549ef00eda57ccc2f88cb71f))
* **examples:** Control sets cleanup with signed ([#65](https://github.com/agentcontrol/agent-control/issues/65)) ([af7b5fb](https://github.com/agentcontrol/agent-control/commit/af7b5fb44fe800a98c617ee70ae258576e146115))
* **examples:** Update crew ai example to use evaluator ([#93](https://github.com/agentcontrol/agent-control/issues/93)) ([1c65084](https://github.com/agentcontrol/agent-control/commit/1c6508434860ed5bb56c622a721197c5a8f7ad4e))
* **infra:** Add plugins directory to Dockerfile ([#58](https://github.com/agentcontrol/agent-control/issues/58)) ([171d459](https://github.com/agentcontrol/agent-control/commit/171d459377aa294087f0af1561345a5e010120cb))
* **infra:** install engine/evaluators in server image ([#14](https://github.com/agentcontrol/agent-control/issues/14)) ([d5ae157](https://github.com/agentcontrol/agent-control/commit/d5ae1571071afd34a00b376e650d9e1ce02f0b2d))
* **models:** use StrEnum for error enums ([#12](https://github.com/agentcontrol/agent-control/issues/12)) ([3f41c9f](https://github.com/agentcontrol/agent-control/commit/3f41c9f974ba5afe873f30197aba7f2ff142f616))
* **sdk-ts:** add conventional commits preset dependency ([#55](https://github.com/agentcontrol/agent-control/issues/55)) ([540fe9d](https://github.com/agentcontrol/agent-control/commit/540fe9df8fc69f223218ef2defbcc662ab3a902a))
* **sdk-ts:** export npm token for semantic-release npm auth ([#54](https://github.com/agentcontrol/agent-control/issues/54)) ([1b6b993](https://github.com/agentcontrol/agent-control/commit/1b6b993eaed8c63ea4e61b21bc4fb27accaa2a49))
* **sdk:** 54253 add steer action and example ([#38](https://github.com/agentcontrol/agent-control/issues/38)) ([bf2380a](https://github.com/agentcontrol/agent-control/commit/bf2380aea5c879c77feb8f84a7fa14be5aa658b8))
* **sdk:** a bug in docker file ([#46](https://github.com/agentcontrol/agent-control/issues/46)) ([12d1794](https://github.com/agentcontrol/agent-control/commit/12d1794e3e7218eef10e371e12b001774bd81a68))
* **sdk:** Add step_name as parameter to control ([#25](https://github.com/agentcontrol/agent-control/issues/25)) ([19ade9d](https://github.com/agentcontrol/agent-control/commit/19ade9dcd69e264a62ccedf711722ef891d1b407))
* **sdk:** emit observability events for SDK-evaluated controls and fix non_matches propagation ([#24](https://github.com/agentcontrol/agent-control/issues/24)) ([6a9da69](https://github.com/agentcontrol/agent-control/commit/6a9da69aeb89a0a0a207f05fcbb03f1260faa40e))
* **sdk:** enforce UUID agent IDs ([#9](https://github.com/agentcontrol/agent-control/issues/9)) ([5ccdbd0](https://github.com/agentcontrol/agent-control/commit/5ccdbd04c73b50e86362ca3e4204cb0e84fa1b5c))
* **sdk:** Fix logging  ([#77](https://github.com/agentcontrol/agent-control/issues/77)) ([b1f078c](https://github.com/agentcontrol/agent-control/commit/b1f078c52c29ac048a9bcbea09252786e842acbd))
* **sdk:** plugin to evaluator.. agent_protect to agent_control ([#88](https://github.com/agentcontrol/agent-control/issues/88)) ([fc9b088](https://github.com/agentcontrol/agent-control/commit/fc9b088fcd091132a1e38deae372b73fc2834beb))
* **server:** enforce public-safe API error responses ([#20](https://github.com/agentcontrol/agent-control/issues/20)) ([e50d817](https://github.com/agentcontrol/agent-control/commit/e50d817e2b81347c9143dcae8d461e7e3e581fd9))
* **server:** Feature/56688 fix docker and create bash ([#45](https://github.com/agentcontrol/agent-control/issues/45)) ([7277e27](https://github.com/agentcontrol/agent-control/commit/7277e2730c16e717ad5ba8248b946252b22e69cb))
* **server:** Feature/56688 fix image bug ([#48](https://github.com/agentcontrol/agent-control/issues/48)) ([71e6b44](https://github.com/agentcontrol/agent-control/commit/71e6b44f3cdee26c7a97a2cfc0ef6223e52bdb3a))
* **server:** fix alembic migrations ([#47](https://github.com/agentcontrol/agent-control/issues/47)) ([c19c17c](https://github.com/agentcontrol/agent-control/commit/c19c17c6359b031bf5d69e81bfe72054bd09f40c))
* **server:** reject initAgent UUID/name mismatch ([#13](https://github.com/agentcontrol/agent-control/issues/13)) ([19d61ff](https://github.com/agentcontrol/agent-control/commit/19d61ff1e1605925162eca31bacbe35eddeb5c17))
* tighten evaluation error handling and preserve control data ([52a1ef8](https://github.com/agentcontrol/agent-control/commit/52a1ef8127aca382e373ee6b6433a2d527e6e5e2))
* **ui:** Fix UI and clients for simplified step schema ([#75](https://github.com/agentcontrol/agent-control/issues/75)) ([be2aaf0](https://github.com/agentcontrol/agent-control/commit/be2aaf0ae43a9051cb60ce3597f089307f731d0a))
* **ui:** json validation ([#10](https://github.com/agentcontrol/agent-control/issues/10)) ([a0cd5af](https://github.com/agentcontrol/agent-control/commit/a0cd5af4a05a01fa7e5f8824001659ebc6bee7bc))
* **ui:** selector subpaths issue ([#34](https://github.com/agentcontrol/agent-control/issues/34)) ([79cb776](https://github.com/agentcontrol/agent-control/commit/79cb776032cedfacac5f9480151acf184a9921a3))
* **ui:** UI feedback fixes ([#27](https://github.com/agentcontrol/agent-control/issues/27)) ([6004761](https://github.com/agentcontrol/agent-control/commit/60047619ccbd1876100a38e02537d6987d8a02f7))

### Code Refactoring

* **evaluators:** rename plugin to evaluator throughout  ([#81](https://github.com/agentcontrol/agent-control/issues/81)) ([0134682](https://github.com/agentcontrol/agent-control/commit/0134682c1d0f167528d7267507dbcf3a1e7b3192))
* **evaluators:** split into builtin + extra packages for PyPI ([#5](https://github.com/agentcontrol/agent-control/issues/5)) ([0e0a78a](https://github.com/agentcontrol/agent-control/commit/0e0a78a9fa9c39a5709299c2e3d77c0609110280))
* **models:** simplify step model and schema ([#70](https://github.com/agentcontrol/agent-control/issues/70)) ([4c1d637](https://github.com/agentcontrol/agent-control/commit/4c1d6378a4a05edc44f02fa78c1698b9203da81b))

# Changelog

All notable changes to the TypeScript SDK are documented in this file.
