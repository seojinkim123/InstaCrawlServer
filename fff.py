import httpx
import json
from typing import Dict, List, Union
from urllib.parse import quote

INSTAGRAM_DOCUMENT_ID = "8845758582119845"  # const id for post documents instagram.com


def scrape_post_media(url_or_shortcode: str, quality: str = "high") -> List[str]:
    """
    인스타그램 게시물에서 이미지/비디오 URL들 추출
    
    Args:
        url_or_shortcode: 인스타그램 URL 또는 shortcode
        quality: 이미지 품질 선택 ("high", "medium", "low")
                - "high": 1080x1350 (원본 크기)
                - "medium": 750x937 (중간 크기) 
                - "low": 640x800 (썸네일)
    
    Returns:
        List[str]: URL 배열
        ["https://...", "https://...", "https://..."]
    """
    # shortcode 추출
    if "http" in url_or_shortcode:
        shortcode = url_or_shortcode.split("/p/")[-1].split("/")[0]
    else:
        shortcode = url_or_shortcode
    
    print(f"인스타그램 게시물 스크래핑 중: {shortcode}")

    # API 요청 준비
    variables = quote(json.dumps({
        'shortcode': shortcode,
        'fetch_tagged_user_count': None,
        'hoisted_comment_id': None,
        'hoisted_reply_id': None
    }, separators=(',', ':')))
    
    body = f"variables={variables}&doc_id={INSTAGRAM_DOCUMENT_ID}"
    url = "https://www.instagram.com/graphql/query"

    # HTTP 요청
    result = httpx.post(
        url=url,
        headers={
            "content-type": "application/x-www-form-urlencoded",
            "x-csrftoken": "MXu5wPd59xPx1WWFL5jTyfxGsVFKB6Tp"
        },
        data=body
    )
    
    data = json.loads(result.content)
    post_data = data["data"]["xdt_shortcode_media"]
    
    media_list = extract_media_urls(post_data, quality)
    
    # URL 배열로 변환
    return [media['url'] for media in media_list]


def extract_media_urls(post_data: Dict, quality: str = "high") -> List[Dict[str, Union[str, bool]]]:
    """
    게시물 데이터에서 미디어 URL들 추출 (이미지 + 비디오)
    
    Args:
        post_data: 인스타그램 API 응답 데이터
        quality: 이미지 품질 ("high", "medium", "low")
    
    Returns:
        List[Dict]: 미디어 정보들
    """
    media_list = []
    
    # 품질별 인덱스 설정
    quality_index = {
        "low": 0,     # 640x800
        "medium": 1,  # 750x937  
        "high": 2     # 1080x1350
    }
    
    index = quality_index.get(quality, 2)  # 기본값은 high
    
    # 캐러셀 게시물인지 확인
    if post_data.get("__typename") == "XDTGraphSidecar":
        # 캐러셀: 여러 미디어
        children = post_data.get("edge_sidecar_to_children", {}).get("edges", [])
        
        for i, child in enumerate(children):
            node = child.get("node", {})
            is_video = node.get("is_video", False)
            
            if is_video:
                # 비디오 처리
                video_url = node.get("video_url")
                if video_url:
                    media_list.append({
                        'url': video_url,
                        'is_video': True,
                        'type': 'video',
                        'index': i
                    })
            else:
                # 이미지 처리
                display_resources = node.get("display_resources", [])
                
                if display_resources and len(display_resources) > index:
                    media_list.append({
                        'url': display_resources[index]["src"],
                        'is_video': False,
                        'type': 'image',
                        'index': i
                    })
                elif display_resources:
                    # 요청한 품질이 없으면 가장 높은 품질 사용
                    media_list.append({
                        'url': display_resources[-1]["src"],
                        'is_video': False,
                        'type': 'image',
                        'index': i
                    })
                
    else:
        # 단일 미디어 게시물
        is_video = post_data.get("is_video", False)
        
        if is_video:
            # 단일 비디오
            video_url = post_data.get("video_url")
            if video_url:
                media_list.append({
                    'url': video_url,
                    'is_video': True,
                    'type': 'video',
                    'index': 0
                })
        else:
            # 단일 이미지
            display_resources = post_data.get("display_resources", [])
            
            if display_resources and len(display_resources) > index:
                media_list.append({
                    'url': display_resources[index]["src"],
                    'is_video': False,
                    'type': 'image',
                    'index': 0
                })
            elif display_resources:
                media_list.append({
                    'url': display_resources[-1]["src"],
                    'is_video': False,
                    'type': 'image',
                    'index': 0
                })
    
    return media_list



# def get_post_info(url_or_shortcode: str) -> Dict:
#     """
#     게시물의 기본 정보와 모든 미디어 URL들을 함께 반환
    
#     Returns:
#         Dict: {
#             'shortcode': str,
#             'caption': str,
#             'media_count': int,
#             'image_count': int,
#             'video_count': int,
#             'media': List[Dict],  # 전체 미디어 리스트
#             'images': {
#                 'high': List[str],
#                 'medium': List[str], 
#                 'low': List[str]
#             },
#             'videos': List[str],
#             'owner': str,
#             'post_date': str
#         }
#     """
#     # shortcode 추출
#     if "http" in url_or_shortcode:
#         shortcode = url_or_shortcode.split("/p/")[-1].split("/")[0]
#     else:
#         shortcode = url_or_shortcode
    
#     print(f"게시물 정보 가져오는 중: {shortcode}")

#     # API 요청
#     variables = quote(json.dumps({
#         'shortcode': shortcode,
#         'fetch_tagged_user_count': None,
#         'hoisted_comment_id': None,
#         'hoisted_reply_id': None
#     }, separators=(',', ':')))
    
#     body = f"variables={variables}&doc_id={INSTAGRAM_DOCUMENT_ID}"
#     url = "https://www.instagram.com/graphql/query"

#     result = httpx.post(
#         url=url,
#         headers={
#             "content-type": "application/x-www-form-urlencoded",
#             "x-csrftoken": "MXu5wPd59xPx1WWFL5jTyfxGsVFKB6Tp"
#         },
#         data=body
#     )
    
#     data = json.loads(result.content)
#     post_data = data["data"]["xdt_shortcode_media"]
    
#     # 캡션 추출
#     caption_edges = post_data.get("edge_media_to_caption", {}).get("edges", [])
#     caption = caption_edges[0]["node"]["text"] if caption_edges else ""
    
#     # 모든 미디어 가져오기
#     all_media = extract_media_urls(post_data, "high")
    
#     # 게시물 정보 구성
#     post_info = {
#         'shortcode': shortcode,
#         'caption': caption,
#         'media_count': len(all_media),
#         'image_count': len([m for m in all_media if m['type'] == 'image']),
#         'video_count': len([m for m in all_media if m['type'] == 'video']),
#         'media': all_media,  # 전체 미디어 (순서 포함)
#         'images': {
#             'high': extract_media_urls(post_data, "high"),
#             'medium': extract_media_urls(post_data, "medium"),
#             'low': extract_media_urls(post_data, "low")
#         },
#         'videos': [m['url'] for m in all_media if m['type'] == 'video'],
#         'owner': post_data.get("owner", {}).get("username", ""),
#         'post_date': post_data.get("taken_at_timestamp", "")
#     }
    
#     # 이미지만 필터링
#     post_info['images']['high'] = [m['url'] for m in post_info['images']['high'] if m['type'] == 'image']
#     post_info['images']['medium'] = [m['url'] for m in post_info['images']['medium'] if m['type'] == 'image']
#     post_info['images']['low'] = [m['url'] for m in post_info['images']['low'] if m['type'] == 'image']
    
#     return post_info


# def download_media(media_list: List[Dict], download_path: str = "./downloads/") -> List[str]:
#     """
#     미디어 파일들을 다운로드
    
#     Args:
#         media_list: scrape_post_media()의 결과
#         download_path: 다운로드 경로
    
#     Returns:
#         List[str]: 다운로드된 파일 경로들
#     """
#     import os
#     from pathlib import Path
    
#     # 다운로드 폴더 생성
#     Path(download_path).mkdir(parents=True, exist_ok=True)
    
#     downloaded_files = []
    
#     for i, media in enumerate(media_list):
#         url = media['url']
#         media_type = media['type']
#         extension = 'mp4' if media_type == 'video' else 'jpg'
#         filename = f"{i+1:02d}_{media_type}.{extension}"
#         filepath = os.path.join(download_path, filename)
        
#         try:
#             print(f"다운로드 중: {filename}")
#             response = httpx.get(url)
#             response.raise_for_status()
            
#             with open(filepath, 'wb') as f:
#                 f.write(response.content)
            
#             downloaded_files.append(filepath)
#             print(f"✅ 완료: {filename}")
            
#         except Exception as e:
#             print(f"❌ 실패: {filename} - {e}")
    
#     return downloaded_files


# 사용 예시
if __name__ == "__main__":
    # 예시 사용법
    shortcode = "DGAq0PCyD9P"  # 또는 전체 URL
    
    # 1. 모든 미디어 가져오기 (이미지 + 비디오)
    all_media = scrape_post_media(shortcode, "high")
    
    print(all_media)
    
    # # 2. 이미지만 가져오기
    # images_only = scrape_images_only(shortcode, "high")
    # print(f"이미지만 ({len(images_only)}개):")
    # for i, url in enumerate(images_only, 1):
    #     print(f"{i}. {url}")
    
    # print("\n" + "="*30 + "\n")
    
    # # 3. 비디오만 가져오기
    # videos_only = scrape_videos_only(shortcode)
    # print(f"비디오만 ({len(videos_only)}개):")
    # for i, url in enumerate(videos_only, 1):
    #     print(f"{i}. {url}")
    
    # print("\n" + "="*50 + "\n")
    
    # 4. 전체 정보 가져오기
    # post_info = get_post_info(shortcode)
    # print("게시물 전체 정보:")
    # print(f"작성자: @{post_info['owner']}")
    # print(f"총 미디어: {post_info['media_count']}개")
    # print(f"이미지: {post_info['image_count']}개")
    # print(f"비디오: {post_info['video_count']}개")
    # print(f"캡션: {post_info['caption']}")
    
    # 5. 다운로드 예시 (주석 해제하여 사용)
    # downloaded = download_media(all_media, "./downloads/")
    # print(f"\n다운로드 완료: {len(downloaded)}개 파일")