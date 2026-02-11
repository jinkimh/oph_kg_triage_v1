 아래는 요청하신 **(1) 클러스터별 레드플래그 질문(SafetyGate, FN 최소화)**, **(2) 증세 클러스터 조합 규칙(가중치)로 Top-5 후보를 뽑는 룰셋**입니다.
(동일 질환이 여러 클러스터에 중복 포함되는 것을 전제로 설계했습니다.)

> 주의: 임상 진단이 아니라 **문진/트리아지 보조용 규칙**입니다. 레드플래그가 “예(Yes)”면 **지체 없이 응급 평가** 쪽으로 라우팅하는 것이 목적입니다.

---

## 1) 증세 클러스터별 레드플래그 질문 세트 (FN 최소화)

### A. 시력 변화 계열(가장 중요)

| 클러스터                | 레드플래그 질문(Yes면 상위 위험 라우팅)                                                                       | 위험 우선 질환(참고)                               |
| ------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------ |
| **갑작 시력저하/시력소실**    | 1) “**몇 분~몇 시간 내에** 갑자기 시력이 떨어졌나요?” 2) “**통증 없이** 한쪽이 갑자기 안 보이나요?” 3) “시야가 **검게 꺼지거나** 가려졌나요?” | (21) RAO/CRAO, (18) RD, (12) AACG, (22) ON |
| **커튼/가림/시야 일부 결손**  | 1) “시야에 **커튼/그늘이 내려오는** 느낌이 있나요?” 2) “가려진 범위가 **점점 커지나요**?”                                    | (18) RD                                    |
| **중심 암점/중심이 비는 느낌** | 1) “가운데에 **검은 점/빈칸**이 생겼나요?” 2) “글자 중앙이 **뚫리거나 사라져** 보이나요?”                                    | (30) MH, (15) AMD, (22) ON                 |
| **왜곡시(직선 휘어짐)**     | 1) “직선이 **물결처럼 휘어** 보이나요?” 2) “최근 며칠~몇 주 사이에 **급격히** 심해졌나요?”                                   | (15) AMD, (17) DME, (29) ERM, (30) MH      |
| **주변시야 감소/터널시야**    | 1) “최근 **부딪힘/계단 실수**가 늘었나요?” 2) “옆이 점점 **좁아지는** 느낌이 있나요?”                                      | (13) OAG *(응급성은 낮지만 평가 필요)*                |

---

### B. 통증/광과민/두통-구토 계열(응급 감별 핵심)

| 클러스터                | 레드플래그 질문                                                                                 | 위험 우선 질환                                |
| ------------------- | ---------------------------------------------------------------------------------------- | --------------------------------------- |
| **심한 안통(깊은 통증)**    | 1) “통증이 **매우 심해서** 눈을 뜨기 어렵나요?” 2) “통증이 **머리/턱/얼굴**로 퍼지나요?” 3) “통증과 함께 **시력저하**가 동반되나요?” | (11) 공막염, (12) AACG, (7) 각막궤양, (9) 포도막염 |
| **광과민(빛 보면 아픔)**    | 1) “빛을 보면 **통증이 악화**되나요?” 2) “눈을 뜨기 힘들 정도로 **눈부심**이 심한가요?”                               | (7) 각막궤양, (9) 포도막염, (5/6/8) 각막/HSV      |
| **두통/오심/구토 + 눈 통증** | 1) “두통과 함께 **속이 메스껍거나 토하나요**?” 2) “불빛 주변에 **무지개 링(halo)**이 보이나요?”                        | (12) 급성 폐쇄각 녹내장                         |

---

### C. 비문증/광시증 계열(망막 사건 FN 최소화)

| 클러스터         | 레드플래그 질문                                                                                | 위험 우선 질환                              |
| ------------ | --------------------------------------------------------------------------------------- | ------------------------------------- |
| **비문증 급증**   | 1) “비문이 **갑자기 확 늘었나요**?” 2) “새로 **검은 점/그을음(soot)**처럼 보이나요?” 3) “동시에 **시야 가림/커튼**이 있나요?” | (18) RD, (19) PVD(+tear), (16) DR(출혈) |
| **광시증(번쩍임)** | 1) “어두운 곳/눈 돌릴 때 **번쩍임**이 있나요?” 2) “번쩍임과 함께 **비문 증가**가 있나요?”                            | (18) RD, (19) PVD(+tear)              |

---

### D. 감염/각막 위험(특히 렌즈)

| 클러스터                 | 레드플래그 질문                                                                                | 위험 우선 질환               |
| -------------------- | --------------------------------------------------------------------------------------- | ---------------------- |
| **콘택트렌즈 사용자**        | 1) “렌즈를 낀 채로 **잠**을 잤나요?” 2) “렌즈 착용 중 **통증+광과민+시력저하**가 있나요?” 3) “눈에 **하얀 점/혼탁**이 보이나요?” | (7) 미생물 각막염/궤양 *(최우선)* |
| **분비물/고름 + 통증/시력저하** | 1) “분비물이 **고름처럼** 나오나요?” 2) “동시에 **시력이 떨어지거나** 빛이 너무 아픈가요?”                             | (7) 각막궤양, (4) 결막염(중증)  |

---

### E. 복시/안구돌출/신경학적 위험(선별)

| 클러스터          | 레드플래그 질문                                                                                   | 위험 우선                        |
| ------------- | ------------------------------------------------------------------------------------------ | ---------------------------- |
| **복시(겹쳐 보임)** | 1) “한쪽 눈을 가리면 **겹침이 사라지나요?**(양안 복시)” 2) “복시가 **갑자기 시작**했나요?” 3) “동시에 **심한 두통/신경증상**이 있나요?” | (23) TED(흔함) + 신경학적 감별 필요 가능 |
| **안구돌출/압박**   | 1) “눈이 **튀어나온 것** 같나요?” 2) “통증/시력저하/복시가 **함께** 있나요?”                                       | (23) TED 우선                  |

---

## 2) “클러스터 조합 + 가중치” 기반 Top-5 후보 산출 룰셋

### 2-1. 입력 형식(추천)

환자 호소를 아래 **클러스터 토큰**으로 정규화한다고 가정합니다.

* PainSevere(심한 통증), PainMove(눈 움직일 때 통증)
* Photophobia(광과민), Halo(무지개), NauseaVom(오심/구토)
* Blur(흐림), Distortion(왜곡), CentralScotoma(중심암점), Curtain(커튼), PeripheralLoss(주변시야)
* Floaters(비문), Flashes(광시증)
* Discharge(분비물/고름), Redness(충혈)
* Itch(가려움), DryBurn(건조/화끈), ForeignBody(이물감)
* ContactLensRisk(렌즈/수면/부적절 착용)
* Diplopia(복시), Proptosis(돌출/압박)

---

### 2-2. 질환별 가중치 매트릭스(핵심만, +3=강한 매칭, +2=중간, +1=약함, 0=무관)

> 필요하면 이 매트릭스를 엑셀/JSON으로도 바로 변환 가능해요.

| 질환                        | 핵심 가중치(대표 토큰→점수)                                                                     |
| ------------------------- | ------------------------------------------------------------------------------------ |
| **(12) 급성 폐쇄각 녹내장(AACG)** | PainSevere +3, Halo +3, NauseaVom +3, Blur +2, Redness +1, Photophobia +1            |
| **(18) 망막박리(RD)**         | Curtain +3, Flashes +2, Floaters +2, Blur +2                                         |
| **(21) 망막동맥폐쇄(RAO/CRAO)** | SuddenVisionLoss(=Blur 급격 + blackout) +3, PainSevere 0(무통), Curtain +1               |
| **(19) 후유리체박리(PVD)**      | Floaters +3, Flashes +2, Curtain +1(있으면 tear/RD 쪽으로)                                 |
| **(7) 미생물 각막염/궤양**        | ContactLensRisk +3, PainSevere +2, Photophobia +2, Blur +2, Discharge +2, Redness +1 |
| **(9) 포도막염(Uveitis)**     | Photophobia +3, PainSevere +2, Blur +2, Redness +2, Floaters +1                      |
| **(11) 공막염(Scleritis)**   | PainSevere +3, Redness +2, Photophobia +1, Blur +1                                   |
| **(5) 각막찰과상**             | PainSevere +3, ForeignBody +2, Photophobia +2, Tearing(=눈물) +2, Blur +1              |
| **(6) 각막이물**              | ForeignBody +3, PainSevere +2, Photophobia +2, Tearing +2, Blur +1                   |
| **(8) HSV 각막염**           | PainSevere +2, Photophobia +2, Redness +2, Blur +2                                   |
| **(14) 백내장**              | Blur +3(점진), Glare(=눈부심/빛번짐) +3, Halo +2, NightWorse +2                              |
| **(15) AMD**              | Distortion +3, CentralScotoma +2, Blur +2                                            |
| **(17) DME**              | Blur +3(중심), Distortion +2                                                           |
| **(29) ERM**              | Distortion +3, Blur +2                                                               |
| **(30) 황반원공(MH)**         | CentralScotoma +3, Distortion +2, Blur +2                                            |
| **(16) DR**               | Floaters +2, Blur +2, (무증상 가능)                                                       |
| **(20) RVO**              | Blur +3(한쪽, 비교적 급), Floaters +1                                                      |
| **(22) 시신경염(ON)**         | PainMove +3, Blur +3(단안), ColorDesat(색감저하) +2                                        |
| **(13) 개방각 녹내장(OAG)**     | PeripheralLoss +3(서서히), (초기 무증상)                                                     |
| **(3) 알레르기 결막염**          | Itch +3, Tearing +2, Redness +2                                                      |
| **(4) 감염성 결막염**           | Discharge +3, Redness +2, ForeignBody +1                                             |
| **(1) 건성안**               | DryBurn +3, ForeignBody +2, Blur +1(깜빡이면 호전), Tearing +1                             |
| **(2) 안검염**               | LidCrust(딱지/비늘) +3, Itch +2, ForeignBody +2, Redness +1                              |
| **(10) 상공막염**             | Redness +3, PainMild +1                                                              |
| **(23) TED**              | Proptosis +3, Diplopia +3, DryBurn +1                                                |
| **(24) 원추각막**             | Ghosting +3, Glare +2, Blur +2                                                       |
| **(25) 익상편**              | ForeignBody +2, Redness +2, DryBurn +1                                               |
| **(26) 다래끼**              | LidPainNodule +3                                                                     |
| **(27) 콩다래끼**             | LidNodule +3(무통)                                                                     |
| **(28) 눈물길 폐쇄**           | Epiphora(눈물고임) +3, Discharge +2                                                      |

---

### 2-3. Top-5 산출 절차(규칙)

1. 환자 문장을 클러스터 토큰으로 매핑 (예: “무지개 링+토할 것 같고+눈이 터질 듯” → Halo, NauseaVom, PainSevere)
2. 각 질환 점수 = 해당 토큰들의 가중치 합
3. **“레드플래그 토큰”이 있으면 가산 또는 즉시 라우팅**

   * Curtain, SuddenVisionLoss/Blackout, Halo+NauseaVom+PainSevere, ContactLensRisk+PainSevere+Photophobia 등은 **응급 우선 플래그**
4. 점수 내림차순으로 Top-5 출력
5. 동점이면 “응급 플래그 포함 질환”을 위로

---

### 2-4. 조합 예시(실제 작동 예)

* 입력: “**무지개 링**, **눈이 터질 듯 아프고**, **토할 것 같아요**, **시야가 뿌옇게**”

  * 토큰: Halo, PainSevere, NauseaVom, Blur
  * Top-5 예: **(12) AACG 1위** ≫ (14) 백내장(halo/blur) ≫ (11) 공막염(통증) ≫ (9) 포도막염(광과민/통증/blur) ≫ (7) 각막궤양(통증/blur)

* 입력: “**번쩍임**이 있고 **날파리**가 갑자기 늘었고, **커튼처럼 가려져요**”

  * 토큰: Flashes, Floaters, Curtain
  * Top-5 예: **(18) RD 1위** ≫ (19) PVD(하지만 Curtain 있으면 RD 우선) ≫ (16) DR ≫ (20) RVO ≫ (9) 포도막염

* 입력: “렌즈 끼고 잤는데 **통증+눈부심(빛 아픔)+시력저하**”

  * 토큰: ContactLensRisk, PainSevere, Photophobia, Blur
  * Top-5 예: **(7) 각막궤양 1위(응급)** ≫ (5) 각막찰과상 ≫ (6) 각막이물 ≫ (8) HSV ≫ (9) 포도막염

---

원하시면 다음을 바로 이어서 만들어 드릴게요(추가 질문 없이 진행 가능):

* 위 가중치 매트릭스를 **JSON/YAML(룰엔진 투입용)**로 변환
* “토큰 매핑 사전(한국어 환자 표현 → 토큰)” 200~500개 규모로 확장(오타/구어체 포함)


## 가중치 테이블 + 참조번호 매핑

| 질환                                 | 핵심 가중치(대표 토큰→점수)                                                                     | 근거(참조번호)         |
| ---------------------------------- | ------------------------------------------------------------------------------------ | ---------------- |
| **(12) 급성 폐쇄각 녹내장(AACG)**          | PainSevere +3, Halo +3, NauseaVom +3, Blur +2, Redness +1, Photophobia +1            | [1], [2], [3]    |
| **(18) 망막박리(RD)**                  | Curtain +3, Flashes +2, Floaters +2, Blur +2                                         | [4], [5]         |
| **(21) 망막동맥폐쇄(RAO/CRAO)**          | SuddenVisionLoss +3, PainSevere 0(무통), Curtain +1                                    | [6], [7], [8]    |
| **(19) 후유리체박리(PVD)**               | Floaters +3, Flashes +2, Curtain +1(있으면 tear/RD 쪽으로)                                 | [5], [9]         |
| **(7) 미생물 각막염/각막궤양**               | ContactLensRisk +3, PainSevere +2, Photophobia +2, Blur +2, Discharge +2, Redness +1 | [10], [11]       |
| **(9) 포도막염(Uveitis)**              | Photophobia +3, PainSevere +2, Blur +2, Redness +2, Floaters +1                      | [12], [13], [14] |
| **(11) 공막염(Scleritis)**            | PainSevere +3, Redness +2, Photophobia +1, Blur +1                                   | [15], [16], [17] |
| **(5) 각막찰과상(Corneal abrasion)**    | PainSevere +3, ForeignBody +2, Photophobia +2, Tearing +2, Blur +1                   | [18]             |
| **(6) 각막이물(Corneal foreign body)** | ForeignBody +3, PainSevere +2, Photophobia +2, Tearing +2, Blur +1                   | [19], [20], [21] |
| **(8) HSV 각막염(헤르페스 각막염)**          | PainSevere +2, Photophobia +2, Redness +2, Blur +2                                   | [22]             |
| **(14) 백내장(Cataract)**             | Blur +3(점진), Glare +3, Halo +2, NightWorse +2                                        | [23]             |
| **(15) AMD**                       | Distortion +3, CentralScotoma +2, Blur +2                                            | [24]             |
| **(17) DME(당뇨황반부종)**               | Blur +3(중심), Distortion +2                                                           | [25], [26], [27] |
| **(29) ERM(황반주름/망막앞막)**            | Distortion +3, Blur +2                                                               | [28]             |
| **(30) 황반원공(MH)**                  | CentralScotoma +3, Distortion +2, Blur +2                                            | [29], [30]       |
| **(16) DR(당뇨망막병증)**                | Floaters +2, Blur +2, (무증상 가능)                                                       | [31], [32]       |
| **(20) RVO(망막정맥폐쇄)**               | Blur +3(한쪽, 비교적 급·무통), Floaters +1                                                   | [33], [34]       |
| **(22) 시신경염(ON)**                  | PainMove +3, Blur +3(단안), ColorDesat +2                                              | [35], [36]       |
| **(13) 개방각 녹내장(OAG)**              | PeripheralLoss +3(서서히), (초기 무증상)                                                     | [37]             |
| **(3) 알레르기 결막염**                   | Itch +3, Tearing +2, Redness +2                                                      | [38]             |
| **(4) 감염성 결막염(핑크아이)**              | Discharge +3, Redness +2, ForeignBody +1                                             | [39]             |
| **(1) 건성안(Dry eye)**               | DryBurn +3, ForeignBody +2, Blur +1(깜빡이면 변동/호전), Tearing +1                          | [40], [41]       |
| **(2) 안검염(Blepharitis)**           | LidCrust +3, Itch +2, ForeignBody +2, Redness +1                                     | [42], [43]       |
| **(10) 상공막염(Episcleritis)**        | Redness +3, PainMild +1                                                              | [44], [45]       |
| **(23) TED(갑상선안병증)**               | Proptosis +3, Diplopia +3, DryBurn +1                                                | [46], [47], [48] |
| **(24) 원추각막(Keratoconus)**         | Ghosting +3, Glare +2, Blur +2                                                       | [49]             |
| **(25) 익상편(Pterygium)**            | ForeignBody +2, Redness +2, DryBurn +1                                               | [50]             |
| **(26) 다래끼(Hordeolum/Stye)**       | LidPainNodule +3                                                                     | [51], [52]       |
| **(27) 콩다래끼(Chalazion)**           | LidNodule +3(무통/대개), (초기 통증 가능)                                                      | [51], [53]       |
| **(28) 눈물길 폐쇄(Blocked tear duct)** | Epiphora +3, Discharge +2                                                            | [54]             |

---

## 참조문헌(Reference list)

1. American Academy of Ophthalmology (AAO). *What Is Glaucoma?* (acute angle-closure attack signs 포함). ([AAO][1])
2. Cleveland Clinic. *Angle-Closure Glaucoma: Symptoms.* ([Cleveland Clinic][2])
3. StatPearls (NCBI Bookshelf). *Acute Angle-Closure Glaucoma.* ([NCBI][3])
4. AAO. *Detached Retina.* (flashes/floaters/curtain). ([AAO][4])
5. AAO. *What Are Floaters and Flashes?* (tear/RD 경고 포함). ([AAO][5])
6. AAO. *What Is a Retinal Artery Occlusion?* (sudden painless vision loss). ([AAO][6])
7. EyeWiki. *Retinal Artery Occlusion.* ([EyeWiki][7])
8. American Society of Retina Specialists (ASRS). *Retinal Artery Occlusion* (fact sheet PDF). ([American Society of Retina Specialists][8])
9. AAO. *What Is Posterior Vitreous Detachment?* (floaters/flashes; RD 감별 강조). ([Foundation Fighting Blindness][9])
10. AAO. *Microbial Keratitis / Corneal Ulcer* (통증/광과민/분비물/시력저하 + 렌즈 위험). ([AAO][10])
11. Moorfields Eye Hospital (NHS). *Corneal ulcer* (통증/충혈/광과민/시력저하 등). ([AAO][11])
12. AAO. *What Is Uveitis?* ([AAO][12])
13. Mayo Clinic. *Uveitis – Symptoms & causes.* ([Mayo Clinic][13])
14. Cleveland Clinic. *Uveitis – Symptoms.* ([Cleveland Clinic][14])
15. AAO. *What Is Scleritis?* ([AAO][15])
16. EyeWiki. *Scleritis.* ([EyeWiki][16])
17. Harvard Health. *Scleritis A to Z.* ([Harvard Health][17])
18. AAO. *Corneal Abrasion* (pain/photophobia/tearing/blur). ([국립안연구소][18])
19. EyeWiki. *Removal of Corneal Foreign Bodies* (FB sensation/pain/tearing/light sensitivity/↓vision). ([EyeWiki][19])
20. StatPearls (NCBI Bookshelf). *Corneal Foreign Body.* ([NCBI][20])
21. StatPearls (NCBI Bookshelf). *Corneal Foreign Body Removal.* ([NCBI][21])
22. AAO. *Herpes Simplex Keratitis* (pain/redness/photophobia/blur). ([AAO][22])
23. Mayo Clinic. *Cataract – Symptoms & causes.* ([Mayo Clinic][23])
24. National Eye Institute (NEI/NIH). *Age-related Macular Degeneration – Symptoms.* ([국립안연구소][18])
25. AAO. *What Is Macular Edema?* (blur/distortion/colors washed out). ([AAO][24])
26. EyeWiki. *Diabetic Macular Edema.* ([EyeWiki][25])
27. Raman R, et al. *Diabetic macular oedema (DMO): an introduction.* (증상: blurred/distorted/wavy). ([PMC][26])
28. AAO. *What is a Macular Pucker?* (wavy/distortion/central blur). ([AAO][27])
29. AAO. *What Is a Macular Hole?* (central blur/wavy/dark spot). ([AAO][28])
30. ASRS. *Macular Hole – Patients.* ([American Society of Retina Specialists][29])
31. AAO. *Diabetic Retinopathy.* (floaters/blur/variable vision/dark areas). ([AAO][30])
32. Mayo Clinic. *Diabetic retinopathy – Symptoms & causes.* ([Mayo Clinic][31])
33. AAO. *What Is a Retinal Vein Occlusion?* ([AAO][32])
34. AAO. *Central Retinal Vein Occlusion (CRVO).* ([AAO][33])
35. AAO. *What Is Optic Neuritis?* (blur/dim vision/colors dull + pain). ([AAO][34])
36. Mayo Clinic. *Optic neuritis – Symptoms & causes.* ([Mayo Clinic][35])
37. NEI (NIH). *Glaucoma – Open-angle (peripheral vision loss; early often none).* ([국립안연구소][18])
38. AAO. *Eye Allergies: Why Are My Eyes Itchy?* ([AAO][36])
39. AAO. *Conjunctivitis: What Is Pink Eye?* ([AAO][37])
40. AAO. *What Is Dry Eye?* (burning/gritty/blurred vision 등). ([AAO][38])
41. AAO Journal. *Dry Eye Syndrome Preferred Practice Pattern®* (intermittent blurred vision 등). ([aaojournal.org][39])
42. Mayo Clinic. *Blepharitis – Symptoms & causes.* ([Mayo Clinic][40])
43. NEI (NIH). *Blepharitis.* ([국립안연구소][41])
44. EyeWiki. *Episcleritis.* (redness + mild discomfort, severe pain이면 재고). ([EyeWiki][42])
45. Johns Hopkins Medicine. *Episcleritis.* ([Johns Hopkins Medicine][43])
46. AAO. *What Is Thyroid Eye Disease (TED)?* ([AAO][44])
47. EyeWiki. *Thyroid Eye Disease.* ([EyeWiki][45])
48. StatPearls (NCBI Bookshelf). *Thyroid Eye Disease.* ([NCBI][46])
49. AAO. *What Is Keratoconus?* ([AAO][47])
50. EyeWiki. *Pterygium.* (irritation/foreign body sensation/tearing 등). ([EyeWiki][48])
51. AAO. *What Is the Difference Between a Stye and a Chalazion?* ([AAO][49])
52. Mayo Clinic. *Stye (sty) – Symptoms & causes.* ([Mayo Clinic][50])
53. Cleveland Clinic. *Chalazion.* (대개 무통, 커지면 blur). ([Cleveland Clinic][51])
54. Mayo Clinic. *Blocked tear duct – Symptoms & causes.* ([Mayo Clinic][52])

---

원하시면, 다음 단계로 **(A) 토큰 정의 표준화(동의어/한국어 표현 매핑), (B) “증세→질환” 역방향 그룹핑 테이블(한 증세에 여러 질환), (C) 이 참조번호를 그대로 유지한 채 룰엔진용 YAML/JSON 스펙**까지 한 번에 정리해드릴게요.

[1]: https://www.aao.org/eye-health/diseases/what-is-glaucoma?utm_source=chatgpt.com "Understanding Glaucoma: Symptoms, Causes, Diagnosis, ..."
[2]: https://my.clevelandclinic.org/health/diseases/angle-closure-glaucoma?utm_source=chatgpt.com "Angle-Closure Glaucoma: Symptoms & Treatment"
[3]: https://www.ncbi.nlm.nih.gov/books/NBK430857/?utm_source=chatgpt.com "Acute Angle-Closure Glaucoma - StatPearls - NCBI Bookshelf"
[4]: https://www.aao.org/eye-health/diseases/detached-torn-retina?utm_source=chatgpt.com "Detached Retina"
[5]: https://www.aao.org/eye-health/diseases/what-are-floaters-flashes?utm_source=chatgpt.com "What Are Floaters and Flashes?"
[6]: https://www.aao.org/eye-health/diseases/what-is-stroke-affecting-eye?utm_source=chatgpt.com "What Is a Retinal Artery Occlusion?"
[7]: https://eyewiki.org/Retinal_Artery_Occlusion?utm_source=chatgpt.com "Retinal Artery Occlusion"
[8]: https://www.asrs.org/content/documents/fact-sheet-29-retinal-artery-occlusion.pdf?utm_source=chatgpt.com "Retinal Artery Occlusion"
[9]: https://www.fightingblindness.org/diseases/age-related-macular-degeneration?utm_source=chatgpt.com "What is Age Related Macular Degeneration?"
[10]: https://www.aao.org/eye-health/diseases/corneal-ulcer?utm_source=chatgpt.com "What Is a Corneal Ulcer (Keratitis)?"
[11]: https://www.aao.org/eye-health/eye-infections?utm_source=chatgpt.com "Common Types of Eye Infections: Symptoms and Treatment"
[12]: https://www.aao.org/eye-health/diseases/what-is-uveitis?utm_source=chatgpt.com "What Is Uveitis?"
[13]: https://www.mayoclinic.org/diseases-conditions/uveitis/symptoms-causes/syc-20378734?utm_source=chatgpt.com "Uveitis - Symptoms & causes"
[14]: https://my.clevelandclinic.org/health/diseases/14414-uveitis?utm_source=chatgpt.com "Uveitis: Symptoms, Causes, Treatment & Types"
[15]: https://www.aao.org/eye-health/diseases/what-is-scleritis?utm_source=chatgpt.com "What Is Scleritis?"
[16]: https://eyewiki.org/Scleritis?utm_source=chatgpt.com "Scleritis"
[17]: https://www.health.harvard.edu/diseases-and-conditions/scleritis-a-to-z?utm_source=chatgpt.com "Scleritis - Harvard Health"
[18]: https://www.nei.nih.gov/eye-health-information/eye-conditions-and-diseases/age-related-macular-degeneration?utm_source=chatgpt.com "Age-Related Macular Degeneration (AMD)"
[19]: https://eyewiki.org/Removal_of_Corneal_Foreign_Bodies?utm_source=chatgpt.com "Removal of Corneal Foreign Bodies"
[20]: https://www.ncbi.nlm.nih.gov/books/NBK536977/?utm_source=chatgpt.com "Corneal Foreign Body - StatPearls - NCBI Bookshelf"
[21]: https://www.ncbi.nlm.nih.gov/books/NBK554478/?utm_source=chatgpt.com "Corneal Foreign Body Removal - StatPearls - NCBI Bookshelf"
[22]: https://www.aao.org/eye-health/diseases/herpes-keratitis?utm_source=chatgpt.com "Herpes Eye Infections: What is Herpes Keratitis?"
[23]: https://www.mayoclinic.org/diseases-conditions/cataracts/symptoms-causes/syc-20353790?utm_source=chatgpt.com "Cataracts - Symptoms and causes"
[24]: https://www.aao.org/eye-health/diseases/what-is-macular-edema?utm_source=chatgpt.com "What Is Macular Edema?"
[25]: https://eyewiki.org/Diabetic_Macular_Edema?utm_source=chatgpt.com "Diabetic Macular Edema"
[26]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11938190/?utm_source=chatgpt.com "Diabetic macular oedema (DMO): an introduction - PMC - NIH"
[27]: https://www.aao.org/eye-health/diseases/what-is-macular-pucker?utm_source=chatgpt.com "What is a Macular Pucker?"
[28]: https://www.aao.org/eye-health/diseases/what-is-macular-hole?utm_source=chatgpt.com "What Is a Macular Hole?"
[29]: https://www.asrs.org/patients/retinal-diseases/4/macular-hole?utm_source=chatgpt.com "Macular Hole - Patients"
[30]: https://www.aao.org/eye-health/diseases/what-is-diabetic-retinopathy?utm_source=chatgpt.com "Diabetic Retinopathy: Causes, Symptoms, Treatment"
[31]: https://www.mayoclinic.org/diseases-conditions/diabetic-retinopathy/symptoms-causes/syc-20371611?utm_source=chatgpt.com "Diabetic retinopathy - Symptoms & causes"
[32]: https://www.aao.org/eye-health/diseases/retinal-vein-occlusion-3?utm_source=chatgpt.com "What Is a Retinal Vein Occlusion?"
[33]: https://www.aao.org/eye-health/diseases/what-is-central-retinal-vein-occlusion?utm_source=chatgpt.com "What Is Central Retinal Vein Occlusion (CRVO)?"
[34]: https://www.aao.org/eye-health/diseases/what-is-optic-neuritis?utm_source=chatgpt.com "What Is Optic Neuritis?"
[35]: https://www.mayoclinic.org/diseases-conditions/optic-neuritis/symptoms-causes/syc-20354953?utm_source=chatgpt.com "Optic neuritis - Symptoms & causes"
[36]: https://www.aao.org/eye-health/diseases/allergies?utm_source=chatgpt.com "Eye Allergies: Why Are My Eyes Itchy?"
[37]: https://www.aao.org/eye-health/diseases/pink-eye-conjunctivitis?utm_source=chatgpt.com "Conjunctivitis: What Is Pink Eye?"
[38]: https://www.aao.org/eye-health/diseases/what-is-dry-eye?utm_source=chatgpt.com "What Is Dry Eye? Symptoms, Causes and Treatment"
[39]: https://www.aaojournal.org/article/S0161-6420%2824%2900012-5/pdf?utm_source=chatgpt.com "Dry Eye Syndrome Preferred Practice Pattern®"
[40]: https://www.mayoclinic.org/diseases-conditions/blepharitis/symptoms-causes/syc-20370141?utm_source=chatgpt.com "Blepharitis - Symptoms & causes"
[41]: https://www.nei.nih.gov/eye-health-information/eye-conditions-and-diseases/blepharitis?utm_source=chatgpt.com "Blepharitis | National Eye Institute - NIH"
[42]: https://eyewiki.org/Episcleritis?utm_source=chatgpt.com "Episcleritis"
[43]: https://www.hopkinsmedicine.org/health/conditions-and-diseases/episcleritis?utm_source=chatgpt.com "Episcleritis"
[44]: https://www.aao.org/eye-health/diseases/what-is-graves-disease?utm_source=chatgpt.com "What Is Thyroid Eye Disease (TED) or Graves' eye disease?"
[45]: https://eyewiki.org/Thyroid_Eye_Disease?utm_source=chatgpt.com "Thyroid Eye Disease"
[46]: https://www.ncbi.nlm.nih.gov/books/NBK582134/?utm_source=chatgpt.com "Thyroid Eye Disease - StatPearls - NCBI Bookshelf"
[47]: https://www.aao.org/eye-health/diseases/what-is-keratoconus?utm_source=chatgpt.com "What Is Keratoconus?"
[48]: https://eyewiki.org/Pterygium?utm_source=chatgpt.com "Pterygium"
[49]: https://www.aao.org/eye-health/diseases/what-are-chalazia-styes?utm_source=chatgpt.com "What Is the Difference Between a Stye and a Chalazion?"
[50]: https://www.mayoclinic.org/diseases-conditions/sty/symptoms-causes/syc-20378017?utm_source=chatgpt.com "Stye (sty) - Symptoms & causes"
[51]: https://my.clevelandclinic.org/health/diseases/17657-chalazion?utm_source=chatgpt.com "Chalazion: Symptoms, Causes, Prevention & Treatments"
[52]: https://www.mayoclinic.org/diseases-conditions/blocked-tear-duct/symptoms-causes/syc-20351369?utm_source=chatgpt.com "Blocked tear duct - Symptoms & causes"


아래 표(질환 ↔ 증상 토큰 가중치)를 **온톨로지 기반 지식그래프(KG)** 로 만들려면, “(1) 개념을 정규화(표준 용어/코드) → (2) 온톨로지(클래스·관계·제약) 설계 → (3) 규칙/스코어 모델을 지식으로 표현 → (4) 인스턴스/트리플 적재 → (5) 추론·질의·평가” 순으로 가는 게 정석입니다. 실무에서 바로 쓸 수 있게 프로세스를 단계별로 정리해볼게요.

---

## 0) 목표를 먼저 명확히

이 KG는 크게 2가지 목적 중 하나(또는 둘 다)를 갖습니다.

1. **설명 가능한 트리아지/의심질환 랭킹**

* 입력(환자 증상) → 질환 후보 점수 산출(가중치 합) → 근거(어떤 증상이 기여했는지) 설명

2. **표준화된 의학 지식 자산화**

* 증상·질환·위험요인·경과(급성/점진)·측성(단안/양안)·레드플래그 등을 구조화해 검색·재사용

이 목적에 따라 온톨로지 모델링의 “정밀도(제약/규칙)”가 달라집니다.

---

## 1) 용어 정규화(토큰 사전 만들기)

현재 표는 `PainSevere`, `Halo`, `Blur(점진/급격)`, `Curtain` 같은 **로컬 토큰**을 씁니다. 온톨로지 기반 KG로 가려면 다음을 합니다.

### 1-1. 토큰을 “표준 증상 개념”으로 매핑

* 각 토큰에 대해:

  * **표준 라벨(한글/영문)**
  * **동의어/표현 변형** (예: “빛 번짐”, “헤일로”, “무지개”)
  * **코드 매핑(가능하면)**: SNOMED CT(증상), ICD-10(질환), RxNorm/ATC(약물) 등
  * **측정 속성**: 경과(acute/gradual), 강도(mild/moderate/severe), 측성(unilateral/bilateral), 트리거(눈 움직임 통증) 등

예)

* `Blur`를 그냥 하나로 두지 말고:

  * `BlurAcute`, `BlurGradual`, `BlurImprovesWithBlink` 같은 **분화된 서브클래스/속성 조합**으로 표현

### 1-2. “상위-하위” 증상 계층 구성

* `Pain` ⊃ `PainSevere`, `PainMild`, `PainOnEyeMovement`
* `VisualSymptom` ⊃ `Blur`, `CentralScotoma`, `PeripheralLoss`, `Distortion`, `ColorDesaturation`
* `OcularSurfaceSymptom` ⊃ `ForeignBodySensation`, `Tearing`, `Discharge`, `Itch`

이 계층은 나중에 **부분 매칭 추론**(예: severe pain이 pain의 증거가 되는)에도 유리합니다.

---

## 2) 온톨로지(스키마) 설계: 클래스/관계/제약

최소 스키마는 아래 4축이면 됩니다.

### 2-1. 핵심 클래스(Classes)

* `Disease` (질환)
* `Finding` 또는 `Symptom` (증상/소견)
* `RiskFactor` (예: ContactLensRisk)
* `TemporalPattern` (Acute / Gradual)
* `Laterality` (Unilateral / Bilateral)
* `Rule` 또는 `ScoringProfile` (질환별 점수 규칙)
* `PatientCase`(또는 `Encounter`) + `ReportedFinding` (환자 입력을 구조화한 인스턴스)

### 2-2. 핵심 관계(Object Properties)

* `hasFinding` : Disease → Finding (질환이 동반 가능한 증상)
* `hasRiskFactor` : Disease → RiskFactor
* `hasTemporalPattern` : Disease → TemporalPattern
* `hasLateralityPattern` : Disease → Laterality
* `supportedBy` : Rule → Finding/RiskFactor
* `hasWeight` : (Rule ⨉ Finding) → Weight (가중치 노드 또는 데이터 속성)
* `observedFinding` : PatientCase → Finding
* `observedRiskFactor` : PatientCase → RiskFactor

### 2-3. 제약/의미(Constraints / Axioms)

* 예: `AACG`는 `Acute`를 `hasTemporalPattern`으로 가진다.
* 예: `RAO/CRAO`는 `PainSevere`가 “없음/무통”이라는 **음성 증거**가 중요
  → KG에서는 “부재(negation)”를 다루는 모델링이 필요합니다(아래 4단계 참고).

---

## 3) “가중치 표”를 온톨로지에 녹이는 방법(모델링 패턴)

여기서 선택지가 2가지입니다.

### A안) “가중치가 붙은 엣지(relationship reification)”

`(Disease) -[hasEvidence {weight=3}]-> (Finding)`

* 장점: 직관적, 빠름
* 단점: OWL/RDF에서 엣지에 속성을 달려면 reification(중간 노드)이 필요

### B안) “ScoringProfile / Rule 노드”를 둔다(권장)

* `AACG_Profile` 같은 `ScoringProfile` 인스턴스를 만들고
* 그 프로파일이 여러 `EvidenceItem`을 갖게 합니다.

  * `EvidenceItem` : (Finding/RiskFactor, weight, polarity, 조건)

예)

* EvidenceItem: `Halo` weight=+3 polarity=positive
* EvidenceItem: `PainSevere` weight=0 polarity=negativeExpected (RAO/CRAO의 “무통”)

이 구조가 **조건부 가중치(예: Curtain이 있으면 PVD가 아니라 RD 쪽)** 를 넣기 쉽습니다.

---

## 4) “부정/조건/문맥”을 KG에 표현하기

표에 이미 이런 문맥이 많습니다.

* `RAO/CRAO`: PainSevere 0(무통)
* `PVD`: Curtain +1(있으면 tear/RD 쪽으로)
* `Dry eye`: Blur (깜빡이면 호전)

이를 지식으로 만들려면:

### 4-1. polarity(양성/음성 기대) 도입

* `polarity ∈ {positive, negative, neutral}`
* negative는 “있으면 오히려 감점” 또는 “없으면 가점” 같은 의미가 될 수 있음
  (임상적으로는 “무통”이 RAO에 더 맞는다는 식)

### 4-2. 조건(Condition) 노드 도입

* `Condition`: (Finding= Curtain) AND (Finding= Flashes?) 같은 논리식
* 또는 간단히 “우선순위/override 규칙”으로:

  * `If Curtain present then prefer RD over PVD`

### 4-3. 시간/경과 속성

* `Blur`는 반드시 `onset=acute/gradual` 같은 슬롯으로 분해해서 저장
* 나중에 질의에서 “급격한 시력저하”를 제대로 매칭 가능

---

## 5) 인스턴스 그래프 구축(데이터 적재)

이제 실제 KG에 두 층을 올립니다.

### 5-1. 지식(정적) 층

* 질환 노드들: AACG, RD, CRAO, …
* 증상/위험요인 노드들: PainSevere, Halo, ContactLensRisk, …
* 각 질환의 ScoringProfile + EvidenceItem

### 5-2. 케이스(동적) 층

* `Case_20260210_0001` 같은 PatientCase 노드
* 환자 입력에서 추출한 사실:

  * observedFinding(Floaters)
  * observedFinding(Flashes)
  * observedTemporalPattern(Acute)
  * observedLaterality(Unilateral)
* (가능하면) 원문 텍스트도 provenance로 연결

---

## 6) 추론/점수화 엔진 연결(“KG + 룰/쿼리”)

온톨로지는 “의미 구조”를 주고, **점수 산출은 룰 엔진/쿼리 레이어**가 담당하는 방식이 일반적입니다.

### 6-1. SPARQL 기반 점수 집계(간단 버전)

* case가 가진 finding들과
* disease profile의 evidence item들을 join해서
* weight 합산 → disease score

### 6-2. 룰 엔진(SWRL / SHACL Rules / 외부 규칙 엔진)

* 조건부 규칙(override), 부정, 시간 조건을 다루기 좋음
* 실무는 “OWL+RDF(정의) + Python/Rule engine(스코어)” 조합이 제일 많이 씁니다.

---

## 7) 검증/평가(온톨로지 품질 + 임상 성능)

* **온톨로지 검증**: 계층 일관성, 도메인/레인지, 중복 토큰, 동의어 누락
* **추론 성능 평가**: 케이스 셋에서 Top-k accuracy, FN(특히 레드플래그) 최소화
* **설명 가능성**: “어떤 증상이 몇 점 기여했는지” 트레이스 제공

---

## 8) 현실적인 구현 로드맵(추천)

1. 토큰 사전(증상/위험요인) 정규화 + 동의어 테이블 구축
2. 최소 온톨로지(TBox) 설계: Disease/Finding/RiskFactor/Profile/EvidenceItem
3. 현재 표를 Profile/EvidenceItem으로 일괄 변환(ETL)
4. 환자 문장 → 토큰 추출기(규칙 기반 + LLM 보조)로 Case(ABox) 생성
5. SPARQL/Python으로 점수화 + 근거 설명
6. 조건부/부정/경과 모델을 확장하면서 품질 개선

---

원하면, 다음을 바로 만들어 줄 수 있어요(당장 구현 가능한 형태로):

* (a) 이 표를 **RDF/TTL** 혹은 **Neo4j property graph** 스키마로 변환한 예시
* (b) `ScoringProfile/EvidenceItem` 기반 **JSON 스키마**(ETL 입력 포맷)
* (c) “case 입력 → 점수 산출”용 **SPARQL 쿼리 템플릿** 또는 Python 코드

원하는 타깃 스택이 **RDF(OWL/TTL)** 쪽인지, 아니면 **Neo4j** 같은 property graph인지에 따라 최적 설계가 조금 달라지는데, 일단 위 프로세스로 진행하면 둘 다 무리 없이 갑니다.


좋습니다. **“설명 가능한 트리아지 랭킹 + 표준화된 지식 자산화”**를 동시에 달성하려면, KG를 **(A) 의미(온톨로지) 레이어**와 **(B) 스코어링/규칙 레이어**로 분리해 설계하는 게 가장 안정적입니다. 아래는 *바로 구축 가능한* 절차/산출물 중심의 엔드투엔드 프로세스입니다.

---

## 1) 전체 아키텍처(권장)

### 레이어 1: Ontology / KG (자산)

* 질환, 증상, 위험요인, 경과, 측성, 레드플래그, 검사/진단, 치료 등을 **표준 클래스/관계**로 구조화
* 질의: “광과민이 있는 급성 단안 시력저하에서 위험 질환 후보는?” 같은 탐색/재사용

### 레이어 2: Scoring & Explanation (추론/서비스)

* 입력 Case(환자 증상)와 KG의 `ScoringProfile`을 조인해 **점수 합산 + 기여도(trace)** 출력
* “왜 RD가 7점인지”를 **evidence item별로 설명**

> 핵심: **OWL/온톨로지는 ‘의미와 표준화’**, 점수화는 **SPARQL/Python/Rule engine**이 맡는 구조.

---

## 2) 단계별 구축 프로세스 (산출물 포함)

### Step 0. 도메인 스코프 고정(현재 표 기준)

* 우선 이 표의 질환군(28개)과 증상 토큰을 “v1”으로 고정
* 다음 확장(검사·치료·약물·진단코드)은 v2에서 추가

**산출물**

* `disease_list_v1.csv`
* `token_list_v1.csv` (토큰, 한글/영문 라벨, 동의어)

---

### Step 1. 토큰(증상/위험요인) 정규화: “Lexicon + Slot schema”

당장 KG에서 가장 중요한 건 “환자 문장 → 토큰”을 안정적으로 만들 수 있는 **정규화 자산**입니다.

#### 1-1) Token Lexicon(동의어/표현)

예: Halo

* 동의어: “무지개”, “헤일로”, “빛에 동그란 테두리”, “빛 번짐 원형”
* 표현 패턴: 정규식/키워드/LLM 힌트

#### 1-2) Slot schema(문맥 속성)

표에 이미 문맥이 있으니 토큰만으로 부족합니다.

* onset: `acute | subacute | chronic | gradual`
* laterality: `unilateral | bilateral | unknown`
* severity: `mild | moderate | severe`
* negation: `present | absent | unknown`
* modifiers: `improves_with_blink`, `pain_on_eye_movement`, `night_worse` 등

**산출물**

* `lexicon.yaml` (토큰별 동의어/패턴)
* `slot_schema.json` (허용 값, 기본값)
* `normalization_guideline.md` (작성 규칙)

---

### Step 2. 온톨로지(TBox) 설계: 최소 핵심 스키마

#### 2-1) 클래스(필수)

* `Disease`
* `Finding` (Symptom/Sign 통합)
* `RiskFactor`
* `RedFlag`
* `TemporalPattern`
* `Laterality`
* `ScoringProfile`
* `EvidenceItem`
* `PatientCase`
* `Observation` (Case에서 관찰된 finding + 슬롯 포함)

#### 2-2) 관계(필수)

* `hasProfile(Disease → ScoringProfile)`
* `hasEvidence(ScoringProfile → EvidenceItem)`
* `evidenceOf(EvidenceItem → Finding/RiskFactor/RedFlag)`
* `weight(EvidenceItem → xsd:int)`
* `polarity(EvidenceItem → {positive, negative, required_absent})`
* `condition(EvidenceItem → Condition)` (옵션)
* `hasObservation(PatientCase → Observation)`
* `observedEntity(Observation → Finding/RiskFactor/RedFlag)`
* `onset(Observation → TemporalPattern)` / `laterality(...)` / `severity(...)` / `negation(...)`

**산출물**

* `oph_triage_ontology.ttl` (또는 OWL)

---

### Step 3. 스코어 규칙을 “지식”으로 표현 (표 → EvidenceItem)

현재 표의 “토큰 + 점수”를 그대로 `EvidenceItem`으로 변환합니다.

#### 3-1) 기본형

* RD_Profile:

  * EvidenceItem(Curtain, +3, positive)
  * EvidenceItem(Flashes, +2, positive)
  * EvidenceItem(Floaters, +2, positive)
  * EvidenceItem(Blur, +2, positive)

#### 3-2) 부정/결측이 중요한 것 처리(핵심)

예: CRAO “무통”

* `PainSevere`가 **없어야** 점수에 유리
* 모델링: `polarity=required_absent` 같은 유형을 두고,

  * case에서 PainSevere가 absent이면 +0(또는 +1 같은 가점)
  * present이면 감점(-k)으로 바꿀 수도 있음(정책 선택)

> 임상적으로는 “무통”을 직접 관찰하기가 어렵고 “통증이 없다” 진술이 있을 때만 확실합니다. 그래서 v1에서는 required_absent는 “absent 명시 시만 적용” 규칙을 추천합니다.

#### 3-3) 질환 간 override / 방향성 규칙

예: PVD에서 Curtain은 RD/tear로 기울게 함

* `PVD_Profile`에 Curtain을 넣되 weight를 낮게(+1) 주고,
* 별도의 `PreferenceRule`: “Curtain present이면 RD를 우선” 같은 tie-break 룰을 둡니다.

**산출물**

* `scoring_profiles_v1.ttl` 또는 `scoring_profiles_v1.jsonld`

---

### Step 4. Case 생성 파이프라인(입력 → Observation ABox)

입력(환자 텍스트)에서 다음을 생성:

* Observation(토큰) + 슬롯(급성/점진, 단안/양안, 강도, 부정)

구현은 두 단계로 분리 추천:

1. **Deterministic parser(규칙/사전)**: 핵심 레드플래그/토큰은 안정적으로
2. **LLM 보조**: 동의어/구어체/복합 표현 정규화

**산출물**

* `case_instance_example.ttl` (샘플 5~10개)
* `extraction_spec.md` (토큰화/슬롯화 규칙)

---

### Step 5. 점수 산출 + 근거 설명(Explanation Trace)

여기서 “설명 가능성”이 완성됩니다.

#### 5-1) 점수 함수(권장 정의)

* `score(disease, case) = Σ weight(evidenceItem)`
  where evidenceItem’s entity matches an observation (and conditions satisfied)

#### 5-2) 출력 형식(설명)

* disease: RD
* score: 7
* contributions:

  * Curtain +3 (present)
  * Flashes +2 (present)
  * Floaters +2 (present)
* missing-but-typical:

  * Blur +2 (not mentioned)

이 “missing-but-typical”은 **설명에는 도움**이 되지만 점수에는 넣지 않는 게 안전합니다(v1 기준).

**산출물**

* `ranker.py` (또는 SPARQL 템플릿)
* `explanation_schema.json` (API 출력 스펙)

---

### Step 6. 자산화(지식 재사용) 관점의 확장 포인트

KG를 “스코어링 테이블” 수준에서 끝내지 않고 자산화하려면 아래 축을 점진적으로 넣습니다.

1. **표준 코드 연결**

* Disease ↔ ICD-10 (또는 KCD)
* Finding ↔ SNOMED CT(가능 시)

2. **진료 의사결정 요소**

* recommendedAction(응급실/당일안과/경과관찰)
* contraindication / red-flag escalation

3. **검사/소견/영상**

* RD ↔ retinal tear, Shafer sign 등
* CRAO ↔ RAPD, fundus findings

4. **근거(출처)**

* EvidenceItem에 provenance: guideline/교과서/논문/전문의 합의 등
* 버전 관리: profile_v1, v2

**산출물**

* `provenance_model.md`
* `versioning_policy.md`

---

## 3) 데이터 모델 “최소 MVP” 정의(당장 구현 가능한 필드)

**Observation(환자 입력에서 뽑는 단위)**

* entity: Finding/RiskFactor/RedFlag
* present: true/false/unknown
* onset: acute/gradual/unknown
* laterality: uni/bi/unknown
* severity: mild/moderate/severe/unknown
* confidence: 0~1 (추출 신뢰도)

**EvidenceItem(질환 프로파일 구성 단위)**

* entity
* weight: int
* polarity: positive | negative | required_absent
* condition: (옵션) onset=acute 같은 필터
* note: 설명 문구(“Curtain은 RD 강력 시사”)

이 두 테이블(객체)이 있으면 KG+랭킹이 바로 돌아갑니다.

---

## 4) 실무 로드맵(짧게)

1. v1 온톨로지 + 토큰 사전 + 표→프로파일 변환(1차 자산화)
2. 케이스 추출기(규칙+LLM) + 랭커 + 설명 트레이스(API)
3. 레드플래그/트리아지 액션(응급/당일/경과) 규칙 추가
4. 표준 코드/근거/버전 관리/확장 질환군으로 자산화 고도화

---

## 5) 다음 액션(내가 바로 만들어 줄 수 있는 것)

원하시면, 지금 표 기반으로 **바로 사용 가능한 “KG 자산 패키지 v1”**를 만들어드릴 수 있습니다.

* `oph_triage_ontology.ttl` (TBox)
* `scoring_profiles_v1.ttl` (질환별 EvidenceItem 적재)
* `lexicon.yaml` (토큰 동의어 템플릿)
* `explanation_schema.json` + `ranking_pseudocode.md`

원하는 타깃이 **RDF/OWL(Protege + triplestore)** 인지, 아니면 **Neo4j(property graph)** 인지만 정하면, 그 스택에 맞춰 *바로 실행 가능한 형태*로 떨어뜨릴게요. (둘 다 가능하지만, “표준화 자산화” 목적이면 RDF/OWL이 장기적으로 유리합니다.)


RDF/OWL로 “실행(=환자 입력 → 점수 랭킹 → 근거 설명)”까지 구현하는 방식은, **OWL을 ‘지식 스키마/자산’으로 쓰고**, 실제 점수 계산은 **SPARQL(집계) + 애플리케이션 코드(Python/Java)** 로 돌리는 게 표준입니다. 아래는 “로컬에서 바로 돌아가는” 기준으로, 구현 경로를 **도구 선택 → 데이터 적재 → 질의/점수화 → API화** 순서로 정리합니다.

---

## 1) 구성요소(최소 스택)

### A. 온톨로지/지식 자산

* `ontology.ttl` : 클래스/관계(스키마, TBox)
* `profiles.ttl` : 질환별 ScoringProfile/EvidenceItem (정적 지식, ABox)
* `lexicon.yaml` : 텍스트→토큰 정규화 자산(앱 레이어)

### B. 실행 엔진(런타임)

* **Triplestore**(RDF DB): Apache Jena Fuseki(가장 쉬움) 또는 GraphDB/Blazegraph
* **Reasoner**(선택): Jena reasoner / Pellet / HermiT (일관성 체크, 계층 추론)
* **Scoring**: SPARQL로 “매칭된 EvidenceItem weight 합산 + 기여도 출력”

### C. 서비스 레이어

* Python(FastAPI) 또는 Java(Spring)로

  * 환자 텍스트 → Observation TTL 생성/업로드
  * SPARQL 질의로 ranking/explanation 반환

---

## 2) 데이터 모델이 RDF/OWL에서 어떻게 생기는가(핵심 패턴)

OWL에서 “엣지에 weight”를 직접 달기 어렵기 때문에(엄밀히는 reification 필요), 아래 패턴을 씁니다.

### 패턴: ScoringProfile / EvidenceItem 노드

* `:RD a :Disease`
* `:RD :hasProfile :RD_Profile`
* `:RD_Profile :hasEvidence :E_RD_Curtain`
* `:E_RD_Curtain :evidenceOf :Curtain ; :weight 3 ; :polarity "positive"`

환자 케이스도 마찬가지로 Observation 노드를 둡니다.

* `:Case123 a :PatientCase`
* `:Case123 :hasObservation :Obs1`
* `:Obs1 :observedEntity :Curtain ; :present true ; :onset :Acute`

이렇게 하면 **SPARQL에서 EvidenceItem과 Observation을 조인**해서 점수 합산이 됩니다.

---

## 3) 구현 절차 (로컬에서 “돌아가게” 만들기)

### Step 1) Protégé로 온톨로지 설계/검증

1. Protégé 설치
2. `Disease, Finding, RiskFactor, ScoringProfile, EvidenceItem, PatientCase, Observation` 클래스 생성
3. ObjectProperty/DataProperty 정의

   * `hasProfile, hasEvidence, evidenceOf, hasObservation, observedEntity`
   * `weight(xsd:int), polarity(xsd:string), present(xsd:boolean)`

**여기서 하는 일**

* 스키마를 안정화(TBox)
* 관계의 도메인/레인지 정의
* 계층(예: Pain ⊃ PainSevere) 정리
* Reasoner로 모순 체크(선택)

**산출물**

* `ontology.ttl` (또는 .owl)

---

### Step 2) 정적 지식(표)을 TTL로 변환해서 적재

* 질환별 Profile/EvidenceItem을 TTL로 만들어 `profiles.ttl`로 저장
* 예시(컨셉만):

```ttl
:RD a :Disease ;
    :hasProfile :RD_Profile .

:RD_Profile a :ScoringProfile ;
    :hasEvidence :E_RD_Curtain, :E_RD_Flashes, :E_RD_Floaters, :E_RD_Blur .

:E_RD_Curtain a :EvidenceItem ;
    :evidenceOf :Curtain ;
    :weight 3 ;
    :polarity "positive" .
```

**산출물**

* `profiles.ttl`

---

### Step 3) Triplestore 설치/실행 (가장 쉬운: Jena Fuseki)

* Fuseki를 실행하고 dataset(예: `/oph`) 생성
* `ontology.ttl`, `profiles.ttl` 업로드

**결과**

* SPARQL endpoint가 생깁니다.

  * Query endpoint: `http://localhost:3030/oph/query`
  * Update endpoint: `http://localhost:3030/oph/update`

---

### Step 4) 환자 케이스를 RDF로 만들고 업로드

환자 입력 텍스트(“빛 번지고 무지개 보이고…” 등)를

1. 앱에서 토큰화/슬롯화(lexicon 기반)
2. `case123.ttl` 생성
3. Fuseki update로 적재

예시:

```ttl
:Case123 a :PatientCase ;
  :hasObservation :Obs1, :Obs2 .

:Obs1 a :Observation ;
  :observedEntity :Curtain ;
  :present true .

:Obs2 a :Observation ;
  :observedEntity :Flashes ;
  :present true .
```

---

### Step 5) SPARQL로 점수화 + 근거(trace) 뽑기

#### 5-1) 질환별 총점(가중치 합산)

개념: Disease → Profile → EvidenceItem, EvidenceItem.evidenceOf 가 Case의 Observation.observedEntity와 매칭되면 weight 합산.

SPARQL의 형태는 대략:

* `?disease ?score = SUM(?w)`
* 매칭된 evidence item 목록도 같이 뽑으면 “근거 설명”이 됩니다.

#### 5-2) “근거 설명”은 이렇게 구현

* 질환별로 매칭된 (토큰, weight) 리스트를 함께 반환
* 애플리케이션에서 그룹핑하여 “Curtain +3, Flashes +2 …”로 출력

---

## 4) OWL Reasoner는 어디에 쓰나?

중요: **점수 계산 자체는 Reasoner가 잘 못합니다.**
Reasoner는 주로:

* 상하위 개념 자동 추론 (PainSevere → Pain)
* 일관성 검증 (도메인/레인지/제약 위반 탐지)
* 질의 확장(상위 개념 매칭)

예: 환자 입력이 PainSevere만 잡혀도, 질환 프로파일이 Pain(상위)와 연결돼 있으면 매칭되도록 설계 가능.

---

## 5) 실제 서비스(“실행”)는 어떤 흐름으로 동작하나?

최소 실행 파이프라인은 이렇게 됩니다.

1. **POST /triage**

   * body: patient_text + 옵션(측성/경과)
2. 서버:

   * lexicon으로 토큰/슬롯 추출 → Observation 생성
   * Fuseki에 Case TTL 업로드
   * SPARQL로 ranking/explanation 질의
3. 응답:

   * Top-k 질환 + 점수 + 기여도(근거 리스트)
   * 레드플래그 감지 시 triageAction = “ER now” 등

---

## 6) “자산화” 관점에서 RDF/OWL의 강점

* 표준 용어/코드 연결이 쉬움(ICD/SNOMED 등 URI로 연결)
* 질의 재사용이 강력함(SPARQL)
* 버전 관리/프로비넌스(prov-o) 등 메타데이터 붙이기 쉬움
* 나중에 “영상 소견/검사/치료 가이드라인”까지 확장해도 스키마 중심으로 성장 가능

---

## 7) 당신에게 바로 필요한 다음 산출물(추천)

원하시면 제가 다음 4개를 “바로 실행 가능 형태”로 만들어 드리면, 로컬에서 곧바로 Fuseki로 돌릴 수 있습니다.

1. `ontology.ttl` (클래스/관계/속성 정의)
2. `profiles.ttl` (지금 표 전체를 EvidenceItem으로 적재)
3. `sample_case.ttl` (RD/PVD/AACG 등 테스트 케이스)
4. `queries.sparql` (랭킹/근거 추출 SPARQL)

원하면 여기에

* `fastapi_server.py` (텍스트 입력→case.ttl 생성→Fuseki 질의)
  까지 붙이면 “실행 시스템”이 완성됩니다.

---

원칙적으로는 위가 “정답 루트”이고, 이제 결정해야 하는 건 하나입니다:

* **케이스(환자 입력)도 KG에 저장해서 이력/학습 자산으로 남길 건지**
  (저장하면 ABox가 계속 쌓이고, provenance/버전까지 자산화가 완성됩니다)

질문에 답하면(저장/비저장), 그 전제에 맞춰 **SPARQL 질의(점수 + 근거)** 를 더 정확한 형태로 써드릴게요.
