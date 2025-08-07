# Personal Health Dashboard (PHD) Bedrock 모니터링 가이드

AWS Personal Health Dashboard에서 Bedrock 관련 이벤트를 자동으로 모니터링하고 알림을 받는 시스템입니다.

## 📋 PHD란?

Personal Health Dashboard는 AWS에서 제공하는 서비스로, 계정에 영향을 미치는 AWS 서비스 이벤트를 실시간으로 알려줍니다.

### Bedrock 관련 PHD 이벤트 유형
- `AWS_BEDROCK_OPERATIONAL_ISSUE`: 운영 이슈
- `AWS_BEDROCK_API_ISSUE`: API 관련 문제  
- `AWS_BEDROCK_PERFORMANCE_ISSUE`: 성능 저하
- `AWS_BEDROCK_SCHEDULED_MAINTENANCE`: 예정된 유지보수

## 🚀 PHD Bedrock 알림 설정

### 1. 현재 Bedrock PHD 이벤트 확인

```bash
# 현재 발생한 Bedrock 관련 PHD 이벤트 확인
python3 setup_phd_bedrock_alerts.py --check-only
```

### 2. 자동 알림 시스템 설정

```bash
# 이메일 알림과 함께 PHD 모니터링 설정
python3 setup_phd_bedrock_alerts.py --email your-email@example.com
```

### 3. AWS CLI로 직접 확인

```bash
# Bedrock 관련 PHD 이벤트 조회
aws health describe-events --filter services=BEDROCK

# 특정 이벤트의 상세 정보
aws health describe-event-details --event-arns arn:aws:health:region::event/event-id
```

## 📊 구성 요소

### EventBridge 규칙
- **규칙명**: `bedrock-phd-events`
- **이벤트 소스**: `aws.health`
- **필터**: Bedrock 서비스 이벤트만
- **상태**: 활성화

### SNS 토픽
- **토픽명**: `bedrock-phd-alerts`
- **프로토콜**: Email
- **권한**: EventBridge 게시 허용

### 이벤트 패턴
```json
{
  "source": ["aws.health"],
  "detail-type": ["AWS Health Event"],
  "detail": {
    "service": ["BEDROCK"],
    "eventTypeCategory": ["issue", "accountNotification", "scheduledChange"]
  }
}
```

## 🧪 테스트 결과

### 현재 감지된 Bedrock PHD 이벤트
```
현재 Bedrock PHD 이벤트: 3개
- AWS_BEDROCK_OPERATIONAL_ISSUE (us-west-2) - closed
- AWS_BEDROCK_OPERATIONAL_ISSUE (us-east-1) - closed  
- AWS_BEDROCK_OPERATIONAL_ISSUE (us-east-2) - closed
```

### 설정된 리소스
- **SNS 토픽**: `arn:aws:sns:us-east-1:<YourAccountID>:bedrock-phd-alerts`
- **EventBridge 규칙**: `bedrock-phd-events`
- **이메일 구독**: 활성화

## 📧 알림 메시지 예시

### Bedrock 운영 이슈 알림
```json
{
  "알림 유형": "Bedrock PHD 이벤트",
  "서비스": "BEDROCK",
  "이벤트 코드": "AWS_BEDROCK_OPERATIONAL_ISSUE",
  "리전": "us-east-1",
  "시작 시간": "2024-08-07T10:30:00Z",
  "상세 설명": "Amazon Bedrock is experiencing increased error rates..."
}
```

## 🔍 PHD vs 토큰 리밋 모니터링 비교

| 구분 | PHD 모니터링 | 토큰 리밋 모니터링 |
|------|-------------|------------------|
| **목적** | AWS 서비스 장애/이슈 | 계정별 quota 변경 |
| **데이터 소스** | AWS Health API | Service Quotas API |
| **알림 조건** | 서비스 이벤트 발생 | 토큰 리밋 변경/임계값 |
| **실시간성** | 즉시 (이벤트 기반) | 주기적 (5분 간격) |
| **범위** | 전체 AWS 서비스 | 특정 모델 quota |

## 🛠️ 고급 설정

### 1. 여러 리전 PHD 모니터링

```bash
# 각 리전별 EventBridge 규칙 설정
python3 setup_phd_bedrock_alerts.py --region us-east-1 --email admin@company.com
python3 setup_phd_bedrock_alerts.py --region us-west-2 --email admin@company.com
python3 setup_phd_bedrock_alerts.py --region eu-west-1 --email admin@company.com
```

### 2. Slack 통합 (선택사항)

```bash
# SNS에 Slack webhook 추가
aws sns subscribe \
  --topic-arn arn:aws:sns:us-east-1:account:bedrock-phd-alerts \
  --protocol https \
  --notification-endpoint https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK
```

### 3. Lambda 함수로 커스텀 처리

EventBridge 규칙에 Lambda 함수를 타겟으로 추가하여 더 복잡한 알림 로직을 구현할 수 있습니다.

## 🔧 문제 해결

### 1. PHD 이벤트가 보이지 않는 경우
- Health API는 `us-east-1` 리전에서만 작동
- Business 또는 Enterprise Support 플랜 필요 (일부 기능)

### 2. EventBridge 규칙이 트리거되지 않는 경우
- SNS 토픽 권한 확인
- 이벤트 패턴 검증
- CloudWatch Logs에서 EventBridge 로그 확인

### 3. 필요한 IAM 권한

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "health:DescribeEvents",
        "health:DescribeEventDetails",
        "events:PutRule",
        "events:PutTargets",
        "sns:CreateTopic",
        "sns:Subscribe",
        "sns:SetTopicAttributes"
      ],
      "Resource": "*"
    }
  ]
}
```

## 📈 모니터링 시나리오

### 시나리오 1: 정상 상태
- PHD 이벤트 없음
- 시스템 정상 작동

### 시나리오 2: Bedrock 운영 이슈 발생
- PHD에서 `AWS_BEDROCK_OPERATIONAL_ISSUE` 이벤트 감지
- EventBridge가 자동으로 SNS 알림 발송
- 이메일로 즉시 알림 수신

### 시나리오 3: 예정된 유지보수
- `AWS_BEDROCK_SCHEDULED_MAINTENANCE` 이벤트
- 사전 알림으로 서비스 영향 최소화

## 🔗 관련 AWS 서비스

- **AWS Health API**: PHD 이벤트 데이터 소스
- **Amazon EventBridge**: 이벤트 라우팅
- **Amazon SNS**: 알림 발송
- **AWS CloudWatch**: 로그 및 메트릭

이 시스템을 통해 Bedrock 서비스의 전반적인 상태를 실시간으로 모니터링할 수 있습니다.
