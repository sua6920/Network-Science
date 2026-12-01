# 고정 validation batch 100개로 비교하는 MNIST 뉴런 네트워크

## 실행

```bash
git clone --branch mnist-gradient-probes https://github.com/sua6920/Network-Science.git
cd Network-Science
python -m pip install torch torchvision numpy matplotlib networkx scikit-learn
```

기존 코드에서 저장한 gradient_history.pt가 있으면 파일 경로만 지정한다. 저장 파일 안의 모든 epoch를 읽는다.

```bash
python gradient_probes/run.py --history gradient_history.pt --out runs/history42
```

성능과 시간도 측정하려면 같은 초기화와 배치 순서로 다음 두 실행을 비교한다. MNIST 최초 다운로드에는 인터넷이 필요하다. 각 출력 경로는 새 폴더여야 한다.

```bash
python gradient_probes/run.py --baseline-only --out runs/base42
python gradient_probes/run.py --out runs/net42 --epochs 5 --seed 42 --threshold .70 --target .90
```

## 실험 단위

사용자의 원래 설정대로 공식 test split(train=False) 10,000장을 split seed 42로 6,000/3,000/1,000장으로 나눈다. 이 결과는 표준 MNIST test benchmark와 직접 비교할 수 없다. 학습 batch 32, epoch당 188 step, MLP 784→10→20→10, ReLU 두 번, Adam 0.001을 사용한다. 매 epoch 끝에서 validation을 shuffle 없이 batch 30씩 읽는다. 같은 번호의 probe는 같은 이미지 30장이다. 이때 모델은 고정되며 가중치 업데이트는 학습 루프에서만 수행한다. 마지막 1,000장은 이 단계에서 사용하지 않는다.

## 노드 원본과 엣지 점수

관측 학습이 끝나면 출력 폴더의 `gradient_history.pt`에 모든 epoch와 probe의 뉴런별 입력 가중치 gradient 벡터가 저장된다. 예를 들어 `history["epoch2"]["probe17"]["n1"]`은 길이 784의 텐서이다. 원본과 같이 bias는 제외한다. 기본 seed 42는 모델 초기화와 훈련 배치 순서에 적용하며 split seed는 42로 고정한다. baseline-only는 관측 비용 비교용으로 gradient 수집을 생략한다.

각 epoch 폴더의 `edge_scores.csv`는 뉴런 40개의 모든 비순서 쌍(780행)에 대해 source, target, level, change, score, included를 저장한다. 첫 epoch의 change는 빈칸이고 score는 level이다. 이후 score는 두 상관의 최솟값이다. 상수열 때문에 정의되지 않은 상관은 nan이며 필요한 상관이 nan이면 included는 False이다. norms.npy는 원본 벡터에서 계산한 분석용 배열이다.

## 그래프 정의

각 epoch e에서 X[e,p,i]는 probe p의 평균 CE를 입력 가중치 행 i로 미분한 벡터의 L2 norm이다. bias는 제외한다. 첫 은닉층 n1–10, 둘째 은닉층 n11–30, 출력층 n31–40이다. epoch마다 X는 100행 × 40열이다.

* 수준 상관은 X의 두 뉴런 열 사이 Pearson 상관이다. 같은 배치에 두 뉴런이 함께 크게 반응하는지 나타낸다.
* 증감 상관은 D[e]=X[e]-X[e-1]의 두 뉴런 열 사이 Pearson 상관이다. 같은 probe의 전후 차이를 먼저 계산한다. 인접 probe끼리 빼지 않는다.
* epoch 1은 수준 상관만 사용한다. 이후에는 두 상관 모두 threshold 이상인 쌍을 연결하고 두 값의 최솟값을 weight로 쓴다. 상수열 등으로 필요한 상관이 정의되지 않으면 엣지를 제외한다. 그룹은 연결 성분이다.

## 무엇을 읽을까?

|파일|지표와 해석|
|---|---|
|metrics.csv|전체 validation accuracy와 샘플 가중 평균 CE, 누적 학습 step·학습 초·전체 경과 초, probe 역전파 횟수와 시간, 그래프 분석·저장 시간|
|target.json|목표 accuracy(기본 90%)에 처음 도달한 epoch, step, 누적 학습 초 및 검증 시점까지의 전체 경과 초. 미달은 null|
|epoch001/network.png 및 network.graphml|epoch당 주 그래프 한 개. 고정 원형 배치이며 component 번호와 색은 epoch 내부 식별자다. GraphML에는 노드 ID, 성분, 엣지별 상관이 있다.|
|epoch001/norms.npy|100×40 행렬. 행 순서 probe1–100, 열 순서 n1–40|
|graphs.csv|밀도, 엣지·성분·고립 노드 수, 최대 성분 크기. split_half_ari는 홀수 probe 50개와 짝수 probe 50개로 독립적으로 구성한 두 분할의 ARI|
|stability.csv|모든 epoch 쌍의 분할 ARI. 주 비교에는 same_rule=True인 epoch 2 이후 쌍을 사용한다.|
|config.json|해당 실행의 옵션|

기존 .pt에는 예측, 정답별 결과, 소요 시간이 없어 history 모드는 그래프 분석 결과만 출력한다. 기본 분석은 P=100개 probe, N=40개 뉴런에서 상관 계산 O(PN²), norm 행렬 O(PN), 상관행렬 O(N²)이다. 관측 실행은 epoch마다 probe 역전파 100회를 추가한다.

## 가설 판독

먼저 baseline과 관측 실행의 epoch별 accuracy와 CE를 대조한다. 그래프에서 거대 성분 하나나 모두 고립된 분할이 반복되면 높은 ARI만으로 복수 집단의 안정성을 주장하기 어렵다. 여러 성분이 있을 때 epoch 간 ARI와 split_half_ari를 함께 본다. 개별 큰 집단의 변화는 GraphML에서 이전 성분 A와 다음 epoch 성분 B의 Jaccard |A∩B|/|A∪B|가 가장 큰 B를 찾아 이탈한 노드 ID를 확인한다. 홀짝 분할 결과는 같은 모델에서 probe 선택에 대한 민감도 점검이다. 다른 모델·데이터에서의 범용성이나 그룹별 학습률의 성능 개선은 후속 실험에서 검증한다. threshold .70과 목표 .90은 조정 가능한 실험 기본값이다.
