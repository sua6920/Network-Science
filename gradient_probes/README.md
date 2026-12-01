# MNIST에서 뉴런별 gradient 집단은 유지되는가?

저장소 루트에서 실행한다. Python 3.11과 호환되는 CPU용 torch·torchvision 조합을 사용한다. 최초 실행에는 MNIST 다운로드가 필요하다. 출력은 새 디렉터리에만 쓴다.

```bash
python -m pip install torch torchvision numpy matplotlib networkx scikit-learn
python gradient_probes/run.py --out runs/base42 --baseline-only
python gradient_probes/run.py --out runs/net42 --seed 42 --target .90 --threshold .70 --checkpoints 24
```

## 실험 단위

원 코드의 train=False는 공식 test 10,000개를 학습에도 사용한다. 여기서는 공식 train 60,000개를 split seed 42로 섞어 53,910개 학습, 6,000개 성능 검증, 서로 겹치지 않는 30개짜리 고정 probe 3개로 분리한다. 공식 test는 이후 최종 비교용이다. 두 실행은 같은 784→10→20→10 MLP, 초기화, 학습 배치 순서, Adam 0.001을 사용한다. 같은 환경과 seed에서는 epoch별 검증 성능이 일치해야 한다. 검증 CE는 전체 샘플 가중 평균이다.

## 엣지의 관측축

epoch 안에 고르게 배치한 24개 업데이트 직후, 고정 probe p의 평균 CE를 역전파한다. 노드 i의 관측값은 sᵢ(t)=‖∂CEₚ/∂Wᵢ,:‖₂이다. bias는 제외한다. n1–10, n11–30, n31–40은 순서대로 은닉층 1, 은닉층 2, 출력층의 행이다. autograd.grad로 측정하며 probe는 optimizer를 호출하지 않는다.

각 뉴런 쌍의 시간열에서 Pearson r(level)과 연속 관측값 차분의 r(change)를 구한다. 둘 다 유효하고 .70 이상인 쌍을 무방향 엣지로 연결한다. weight는 두 상관계수의 작은 값이다. 상수열로 상관이 정의되지 않으면 엣지를 제외한다. 절댓값을 쓰지 않으므로 반대 방향의 증감은 그룹화 근거에 포함되지 않는다. 가중치 벡터의 방향은 이 측정으로 알 수 없다. 그룹은 threshold 그래프의 연결 성분이다. 간접 경로로 이어진 두 뉴런은 직접 상관이 낮아도 같은 그룹이 될 수 있다.

## 지표와 출력

|질문|파일 및 해석|
|---|---|
|얼마나 잘 학습했나?|metrics.csv의 val_accuracy와 val_ce. 정확도 90%는 변경 가능한 사전 목표다.|
|얼마나 빨리 도달했나?|target.json의 최초 검증 통과 epoch, 누적 optimizer step, 순수 학습 초, 검증 시점까지 경과 초. null은 주어진 epoch 안에 미도달했다는 뜻이다. 검증은 epoch 끝에서만 한다.|
|추가 비용은 얼마인가?|metrics.csv의 epoch별 probe 역전파 횟수·초, 그래프 생성 및 저장 초, 전체 누적 초. 기본값은 epoch당 72회 추가 역전파다. P개 probe, T개 시점, N개 뉴런이면 norm 배열은 O(PTN), 모든 쌍의 상관 계산은 O(PTN²), probe당 상관행렬은 O(N²)이다.|
|네트워크가 어떻게 달라지나?|epoch별 PNG는 같은 원형 좌표를 쓴다. GraphML에는 뉴런 ID, component, 엣지별 level/change가 있다. graphs.csv는 엣지 수·밀도·성분 수·고립 노드 수·최대 성분 크기를 기록한다. norms.npy 축은 probe × checkpoint × neuron이다. config.json에 고정 이미지 인덱스와 시점이 있다.|
|집단이 유지되나?|stability.csv는 같은 probe의 모든 epoch 쌍, 같은 epoch의 모든 probe 쌍에 대해 adjusted Rand index(ARI)를 기록한다. 1이면 분할이 동일하고 0은 우연 일치 기준이다. component 번호와 색은 그래프 내부 표식이다.|

## 가설 판독 순서

1. 같은 seed의 baseline과 네트워크 관측 실행에서 val_accuracy와 val_ce가 일치하는지 확인한다. 시간 비교는 같은 기기에서 여러 번 반복한다.
2. graphs.csv에서 전부 고립되거나 하나의 거대 성분으로 합쳐지는지 먼저 확인한다. 이 경우 ARI가 1이어도 여러 집단의 안정성을 뒷받침하기 어렵다.
3. 같은 probe의 인접 epoch 및 첫 epoch–마지막 epoch ARI를 비교하고 같은 epoch의 probe 간 ARI를 별도로 본다. 큰 집단만 유지된다는 가설은 GraphML에서 각 큰 성분 A와 다음 그래프의 성분 B 사이 최대 Jaccard |A∩B|/|A∪B| 및 이탈 뉴런 ID로 확인한다. 그림의 색 번호만으로 뉴런을 추적하면 안 된다.
4. .70은 탐색용으로 정한 값이다. .60/.80 및 다른 학습 seed에서도 반복한다. 초기화가 다른 실행 사이에서는 뉴런 ID의 직접 대응을 가정하지 않고 안정성 통계의 분포를 비교한다. 고정 probe 반복 측정에는 시간 의존성이 있으므로 엣지를 독립 표본의 유의성 검정 결과로 해석할 수 없다.
5. 여러 비자명한 성분이 epoch와 probe에 걸쳐 재현되면 이후 고정 그룹 학습률 실험을 설계할 근거가 된다. 그때는 단일 학습률, 크기와 학습률 목록을 맞춘 무작위 그룹, 네트워크 그룹을 같은 조건에서 비교해야 그룹 구성 효과를 분리할 수 있다. 현재 단계의 ARI와 정확도로 그룹 학습률의 효과나 다른 모델에서의 범용성을 판정할 수는 없다.
