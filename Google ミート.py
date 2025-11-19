"""
クイックミーティング作成スクリプト（シンプル版）
実行するだけで、すぐにGoogle Meetリンクが作れます！
"""

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import os

SCOPES = ['https://www.googleapis.com/auth/calendar']


def create_quick_meet():
    """
    すぐにミーティングを作成する関数（質問なし）
    """
    # ログイン処理
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    # API に接続
    service = build('calendar', 'v3', credentials=creds)
    
    # 現在時刻から設定
    start_time = datetime.utcnow() + timedelta(minutes=5)
    end_time = start_time + timedelta(hours=1)
    
    # ミーティング設定
    event = {
        'summary': f'クイックミーティング {datetime.now().strftime("%m/%d %H:%M")}',
        'start': {
            'dateTime': start_time.isoformat() + 'Z',
            'timeZone': 'Asia/Tokyo',
        },
        'end': {
            'dateTime': end_time.isoformat() + 'Z',
            'timeZone': 'Asia/Tokyo',
        },
        'conferenceData': {
            'createRequest': {
                'requestId': f'quick-meet-{datetime.now().timestamp()}',
                'conferenceSolutionKey': {'type': 'hangoutsMeet'}
            }
        },
    }
    
    # 作成実行
    event = service.events().insert(
        calendarId='primary',
        body=event,
        conferenceDataVersion=1
    ).execute()
    
    # 結果表示
    meet_link = event['conferenceData']['entryPoints'][0]['uri']
    
    print('\n' + '=' * 60)
    print('[完了] ミーティングリンクができました！')
    print('=' * 60)
    print(f'\n[参加リンク]\n   {meet_link}')
    print(f'\n[ヒント] このリンクをコピーして、参加者に送ってください！')
    print('=' * 60)
    
    return meet_link


if __name__ == '__main__':
    print('*** クイック Google Meet 作成 ***')
    print('-' * 60)
    try:
        create_quick_meet()
    except Exception as e:
        print(f'\n[!] エラー: {e}')
        print('\n[ヒント]')
        print('   1. credentials.json がこのフォルダにあるか確認')
        print('   2. Google Calendar API が有効になっているか確認')
        print('   3. token.json を削除して再度実行')

