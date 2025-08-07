#!/usr/bin/env python3
"""
Personal Health Dashboard Bedrock 알림 설정
Bedrock 관련 PHD 이벤트를 자동으로 모니터링하고 알림을 발송합니다.
"""

import boto3
import json
from botocore.exceptions import ClientError

class PHDBedrockAlerts:
    def __init__(self, region='us-east-1'):
        self.region = region
        self.events_client = boto3.client('events', region_name=region)
        self.sns_client = boto3.client('sns', region_name=region)
        self.health_client = boto3.client('health', region_name='us-east-1')  # Health API는 us-east-1만 지원
        
    def create_sns_topic(self, topic_name='bedrock-phd-alerts'):
        """PHD 알림용 SNS 토픽 생성"""
        try:
            response = self.sns_client.create_topic(Name=topic_name)
            topic_arn = response['TopicArn']
            print(f"SNS 토픽 생성 완료: {topic_arn}")
            return topic_arn
        except ClientError as e:
            print(f"SNS 토픽 생성 오류: {e}")
            return None
    
    def subscribe_email(self, topic_arn, email):
        """이메일 구독 추가"""
        try:
            self.sns_client.subscribe(
                TopicArn=topic_arn,
                Protocol='email',
                Endpoint=email
            )
            print(f"이메일 구독 추가 완료: {email}")
            return True
        except ClientError as e:
            print(f"이메일 구독 오류: {e}")
            return False
    
    def create_eventbridge_rule(self, topic_arn):
        """EventBridge 규칙 생성 - PHD Bedrock 이벤트 감지"""
        rule_name = 'bedrock-phd-events'
        
        # 이벤트 패턴 정의
        event_pattern = {
            "source": ["aws.health"],
            "detail-type": ["AWS Health Event"],
            "detail": {
                "service": ["BEDROCK"],
                "eventTypeCategory": ["issue", "accountNotification", "scheduledChange"]
            }
        }
        
        try:
            # EventBridge 규칙 생성
            self.events_client.put_rule(
                Name=rule_name,
                EventPattern=json.dumps(event_pattern),
                State='ENABLED',
                Description='Bedrock PHD 이벤트 모니터링'
            )
            
            # SNS 토픽을 타겟으로 추가
            self.events_client.put_targets(
                Rule=rule_name,
                Targets=[
                    {
                        'Id': '1',
                        'Arn': topic_arn,
                        'InputTransformer': {
                            'InputPathsMap': {
                                'service': '$.detail.service',
                                'eventTypeCode': '$.detail.eventTypeCode',
                                'region': '$.detail.affectedEntities[0].awsAccountId',
                                'startTime': '$.detail.startTime',
                                'description': '$.detail.eventDescription[0].latestDescription'
                            },
                            'InputTemplate': '''
{
  "알림 유형": "Bedrock PHD 이벤트",
  "서비스": "<service>",
  "이벤트 코드": "<eventTypeCode>",
  "리전": "<region>",
  "시작 시간": "<startTime>",
  "상세 설명": "<description>"
}
'''
                        }
                    }
                ]
            )
            
            print(f"EventBridge 규칙 생성 완료: {rule_name}")
            return True
            
        except ClientError as e:
            print(f"EventBridge 규칙 생성 오류: {e}")
            return False
    
    def add_sns_permission(self, topic_arn):
        """SNS 토픽에 EventBridge 권한 추가"""
        try:
            policy = {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Sid": "AllowEventBridgePublish",
                        "Effect": "Allow",
                        "Principal": {
                            "Service": "events.amazonaws.com"
                        },
                        "Action": "sns:Publish",
                        "Resource": topic_arn
                    }
                ]
            }
            
            self.sns_client.set_topic_attributes(
                TopicArn=topic_arn,
                AttributeName='Policy',
                AttributeValue=json.dumps(policy)
            )
            
            print("SNS 토픽 권한 설정 완료")
            return True
            
        except ClientError as e:
            print(f"SNS 권한 설정 오류: {e}")
            return False
    
    def check_current_bedrock_events(self):
        """현재 Bedrock PHD 이벤트 확인"""
        try:
            response = self.health_client.describe_events(
                filter={
                    'services': ['BEDROCK']
                }
            )
            
            events = response.get('events', [])
            print(f"현재 Bedrock PHD 이벤트: {len(events)}개")
            
            for event in events[:5]:  # 최근 5개만 표시
                print(f"- {event['eventTypeCode']} ({event['region']}) - {event['statusCode']}")
                
            return events
            
        except ClientError as e:
            print(f"PHD 이벤트 조회 오류: {e}")
            return []
    
    def setup_complete_monitoring(self, email):
        """완전한 PHD Bedrock 모니터링 설정"""
        print("=== PHD Bedrock 모니터링 설정 시작 ===")
        
        # 1. 현재 이벤트 확인
        self.check_current_bedrock_events()
        
        # 2. SNS 토픽 생성
        topic_arn = self.create_sns_topic()
        if not topic_arn:
            return False
        
        # 3. 이메일 구독
        if email:
            self.subscribe_email(topic_arn, email)
        
        # 4. SNS 권한 설정
        self.add_sns_permission(topic_arn)
        
        # 5. EventBridge 규칙 생성
        self.create_eventbridge_rule(topic_arn)
        
        print("=== PHD Bedrock 모니터링 설정 완료 ===")
        print(f"SNS 토픽: {topic_arn}")
        print("EventBridge 규칙: bedrock-phd-events")
        
        return True

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='PHD Bedrock 알림 설정')
    parser.add_argument('--email', help='알림 받을 이메일 주소')
    parser.add_argument('--region', default='us-east-1', help='AWS 리전')
    parser.add_argument('--check-only', action='store_true', help='현재 이벤트만 확인')
    
    args = parser.parse_args()
    
    phd_alerts = PHDBedrockAlerts(region=args.region)
    
    if args.check_only:
        phd_alerts.check_current_bedrock_events()
    else:
        phd_alerts.setup_complete_monitoring(args.email)

if __name__ == "__main__":
    main()
