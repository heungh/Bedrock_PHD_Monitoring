#!/usr/bin/env python3
"""
PHD Bedrock 이벤트 시뮬레이션 테스트
"""

import boto3
import json
from datetime import datetime

def send_test_phd_event():
    """테스트용 PHD 이벤트를 EventBridge로 발송"""
    events_client = boto3.client('events', region_name='us-east-1')
    
    # 테스트 PHD 이벤트 데이터
    test_event = {
        "version": "0",
        "id": "test-event-12345",
        "detail-type": "AWS Health Event",
        "source": "aws.health",
        "account": "181136804328",
        "time": datetime.utcnow().isoformat() + "Z",
        "region": "us-east-1",
        "detail": {
            "eventArn": "arn:aws:health:us-east-1::event/BEDROCK/AWS_BEDROCK_OPERATIONAL_ISSUE/TEST_EVENT_12345",
            "service": "BEDROCK",
            "eventTypeCode": "AWS_BEDROCK_OPERATIONAL_ISSUE",
            "eventTypeCategory": "issue",
            "startTime": datetime.utcnow().isoformat() + "Z",
            "region": "us-east-1",
            "statusCode": "open",
            "eventDescription": [
                {
                    "language": "en_US",
                    "latestDescription": "[TEST EVENT] Amazon Bedrock is experiencing increased error rates for Claude 3 Haiku model in the US-EAST-1 region. We are investigating the issue and will provide updates as they become available."
                }
            ],
            "affectedEntities": [
                {
                    "entityValue": "BEDROCK",
                    "awsAccountId": "181136804328"
                }
            ]
        }
    }
    
    try:
        response = events_client.put_events(
            Entries=[
                {
                    'Source': 'aws.health',
                    'DetailType': 'AWS Health Event',
                    'Detail': json.dumps(test_event['detail']),
                    'Time': datetime.utcnow()
                }
            ]
        )
        
        print("테스트 PHD 이벤트 발송 완료")
        print(f"응답: {response}")
        return True
        
    except Exception as e:
        print(f"테스트 이벤트 발송 오류: {e}")
        return False

def send_test_sns_message():
    """SNS로 직접 테스트 메시지 발송"""
    sns_client = boto3.client('sns', region_name='us-east-1')
    topic_arn = "arn:aws:sns:us-east-1:181136804328:bedrock-phd-alerts"
    
    test_message = {
        "알림 유형": "Bedrock PHD 이벤트 (테스트)",
        "서비스": "BEDROCK",
        "이벤트 코드": "AWS_BEDROCK_OPERATIONAL_ISSUE",
        "리전": "us-east-1",
        "시작 시간": datetime.utcnow().isoformat() + "Z",
        "상세 설명": "[테스트] Amazon Bedrock Claude 3 Haiku 모델에서 토큰 처리 지연이 발생하고 있습니다. 현재 조사 중이며 복구 작업을 진행하고 있습니다."
    }
    
    try:
        response = sns_client.publish(
            TopicArn=topic_arn,
            Message=json.dumps(test_message, ensure_ascii=False, indent=2),
            Subject="[테스트] Bedrock PHD 알림 - 운영 이슈"
        )
        
        print("테스트 SNS 메시지 발송 완료")
        print(f"메시지 ID: {response['MessageId']}")
        return True
        
    except Exception as e:
        print(f"SNS 메시지 발송 오류: {e}")
        return False

if __name__ == "__main__":
    print("=== PHD Bedrock 알림 테스트 ===")
    
    print("\n1. EventBridge를 통한 PHD 이벤트 시뮬레이션...")
    send_test_phd_event()
    
    print("\n2. SNS 직접 메시지 발송 테스트...")
    send_test_sns_message()
    
    print("\n테스트 완료. 이메일 확인을 해주세요.")
