# RVC Controller — 소프트웨어공학 팀 프로젝트 #3 · #4

로봇 청소기(RVC) 제어기를 SASD(구조적 분석·설계)로 설계하고, **AI가 만든 테스트(과제 #3)** 와 **사람이 직접 작성한 테스트(과제 #4)** 를 비교하는 저장소입니다.

| 과제 | 주제 | 상태 |
|---|---|---|
| #3 | SASD 기반 설계 + AI(에이전트)가 테스트 코드 작성 | 완료 (제안서 제출) |
| #4 | **사람이** 유닛 테스트를 설계·작성하고 AI 산출물과 비교 | 진행 중 (11/27 ~ 12/11) |

---

## 1. 저장소 구성

| 경로 | 내용 |
|---|---|
| `과제#3/` | 과제 #3 산출물 — `preliminary_requirements.md`(REQ-01~19), SA/SD 문서·다이어그램, 제안서 PPT/PDF |
| `과제#3/sasd/` | **구현 + AI 테스트 원본** — `src/`, `include/`, `tests/`, `simulator/`, `artifacts/` |
| `과제#3/report/` | 제안서 빌드 스크립트, 다이어그램, 스크린샷 |
| `RVC_SASD_{CLAUDE,CODEX,CURSOR}/` | 교수 제공 스킬셋·에이전트 규칙(3종 에이전트용) |
| `unit-소웨공팀플4.md` | 과제 #4 슬라이드 + 11/27 수업 녹음 병합본 (근거 문서) |
| `과제4_수행계획.md` | **과제 #4 수행 계획** — 일정·역할·TC 초안·커버리지 전략 |
| `과제3_AI테스트_케이스목록.md` | 과제 #3 AI 테스트 **40 케이스 전수 목록**(비교 기준) |
| `RVC_SASD_과제4_테스트작성_001-013.pdf` | 과제 #4 안내 슬라이드 13장 |

## 2. 과제 #3 코드 빌드 · 테스트

`과제#3/sasd/`의 상세 설명은 [`과제#3/sasd/README.md`](과제#3/sasd/README.md) 참고. 요약:

```sh
cd "과제#3/sasd"

# macOS (사전: brew install cmake googletest)
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure

# Windows(MSYS2 UCRT64)는 -G Ninja -DCMAKE_PREFIX_PATH=/c/msys64/ucrt64 추가
```

- 테스트는 **GoogleTest 단일** — `tests/test_controller.cpp`(10) + `tests/test_modules.cpp`(30) = **40 케이스**
- 시뮬레이터: `node simulator/server.js` → `http://localhost:8080` (ST-01 ~ ST-20 시나리오)

## 3. 과제 #4 — 사람이 작성하는 테스트

**핵심 제약** (수업 확정 사항, [`과제4_수행계획.md`](과제4_수행계획.md) §1)

- 같은 테스트 케이스를 **GoogleTest(C++)** 와 **CUnit(C)** 로 각각 구현 — 서로 다른 케이스가 아님
- 평가 지표는 **Statement / Branch / MC-DC** 3종, **모두 90% 이상**. Line coverage는 평가하지 않음
- 과제 #3의 AI 테스트는 **비교 대상**이며 그대로 재사용하지 않음 (케이스 단위로 대조)
- 커버리지 이후 **Mutation Testing**(M1 연산자 변경 / M2 조건 삭제 / M3 대입 변경)
- PART 2의 본체는 **에이전트 동작 로그 직접 분석** — "시스템 스펙만 보고 어떻게 유닛 테스트를 만들었는가"
- 과제 #4 전 과정은 **Entire CLI**로 기록한다 (`brew install entire-cli` → `entire enable`, **구현 착수 전** 필수). 과제 #3 로그는 Entire 소급 불가 → Codex/Claude 원본 세션으로 분석

### MC/DC 측정 (gcov는 MC/DC 미지원 → clang instr-profile)

```sh
# 1) MC/DC 계측 빌드
cmake -S "과제#3/sasd" -B build-mcdc \
  -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_C_FLAGS="-fprofile-instr-generate -fcoverage-mapping -fcoverage-mcdc" \
  -DCMAKE_CXX_FLAGS="-fprofile-instr-generate -fcoverage-mapping" \
  -DCMAKE_EXE_LINKER_FLAGS="-fprofile-instr-generate"
cmake --build build-mcdc

# 2) 실행 → 프로파일 병합 → 리포트
LLVM_PROFILE_FILE=rvc.profraw ./build-mcdc/rvc_unit_tests
xcrun llvm-profdata merge -sparse rvc.profraw -o rvc.profdata
xcrun llvm-cov report ./build-mcdc/rvc_unit_tests \
  -instr-profile=rvc.profdata --show-mcdc
```

- `xcrun`이 없으면 `/Library/Developer/CommandLineTools/usr/bin/llvm-profdata`, `.../llvm-cov` 직접 사용
- CMake의 `ENABLE_COVERAGE=ON` 경로는 **gcovr 기반(Statement/Branch)** 이므로 MC/DC에는 위 clang 경로를 사용
- `-fcoverage-mcdc`는 Xcode/CLT의 최신 Apple clang에서 지원 (Apple clang 21에서 동작 확인)

## 4. 저장소 규칙

- **줄바꿈**: `.gitattributes`가 텍스트를 LF로 정규화. Windows 전용 스크립트(`*.cmd`, `*.bat`)만 CRLF 유지, 이미지·PDF·Office는 바이너리로 고정
- **무시 대상**: `.gitignore` 참고 — 빌드 디렉터리, `node_modules/`, gcov/llvm 프로파일, OS·에디터 잡음만 제외
- **산출물은 커밋**: 보고서 PDF/PPTX, 다이어그램, 스크린샷, `artifacts/` 아래 테스트 결과·로그는 증거물이므로 커밋 대상
- **내역까지 함께 전달**할 때는 zip 대신 `git bundle` 권장 (`.git` 포함 zip도 내역은 들어가지만 잡음이 같이 실림)

  ```sh
  git bundle create RVC_SASD.bundle --all      # 받는 쪽: git clone RVC_SASD.bundle
  ```

## 5. 참고 문서

- 과제 #3 제안서: `과제#3/report/과제3_제안서.pptx` / `과제3_제안서_미리보기.pdf`
- 요구사항 원본: `과제#3/preliminary_requirements.md` (REQ-01 ~ REQ-19)
- 수업 근거: `unit-소웨공팀플4.md` (슬라이드 + 녹음 병합, 인용 행 번호 포함)
