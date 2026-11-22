# Django 정적 파일 설정 가이드

## 개요

`manual/` 디렉토리의 빌드 결과를 Django에서 `/static/manual/` 경로로 서빙하는 방법입니다.

## 검색 기능 설정

zensical에서 생성한 `search.json` 파일과 Material for MkDocs 테마를 함께 제공해야 검색 기능이 작동합니다.

**자동 경로 수정:**
- 모든 HTML 파일에는 자동으로 search.json 경로를 수정하는 JavaScript가 포함됩니다
- 경로: `/static/manual/search.json`

## Django 설정

### settings.py

```python
# 정적 파일 URL 설정
STATIC_URL = '/static/'

# 정적 파일 디렉토리 (여러 개 가능)
STATICFILES_DIRS = [
    BASE_DIR / 'manual',  # manual 디렉토리 전체를 /static/manual/로 서빙
]

# 수집된 정적 파일 디렉토리
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

### urls.py (개발 환경)

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
    # ... 기타 URL 패턴
]

# 개발 환경에서 정적 파일 서빙
if settings.DEBUG:
    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATIC_ROOT
    )
    
    # manual 디렉토리에서 직접 서빙
    import os
    from django.views.static import serve
    
    def serve_manual(request, path):
        manual_root = os.path.join(settings.BASE_DIR, 'manual')
        return serve(request, path, document_root=manual_root)
    
    urlpatterns += [
        path('static/manual/<path:path>', serve_manual),
    ]
```

## 빌드 및 배포

### 1. 개발 환경에서 빌드

```bash
# 옵션 1: 자동 빌드 & 경로 수정 (권장)
python3 build_manual.py

# 옵션 2: 수동 빌드
zensical build
python3 fix_assets_path.py
```

### 2. 프로덕션 배포

```bash
# 1. manual 디렉토리 생성
python3 build_manual.py

# 2. Django 정적 파일 수집
python manage.py collectstatic --noinput

# 3. 웹 서버 설정 (Nginx 예시)
# /etc/nginx/sites-available/default
location /static/manual/ {
    alias /path/to/project/manual/;
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

## 파일 구조

```
geocoder-book/
├── manual/                          # 빌드 결과
│   ├── index.html
│   ├── introduction/
│   │   └── index.html
│   ├── assets/
│   │   ├── stylesheets/
│   │   │   └── modern/
│   │   │       └── main.e2cf241e.min.css
│   │   ├── images/
│   │   └── javascripts/
│   ├── search.json
│   └── sitemap.xml
├── pages/                           # 소스 문서
│   ├── index.md
│   ├── introduction.md
│   └── ...
├── zensical.toml                    # Zensical 설정
├── build_manual.py                  # 빌드 스크립트
└── fix_assets_path.py               # 경로 수정 스크립트
```

## 경로 매핑

| 요청 경로 | 실제 파일 | 설명 |
|---------|---------|------|
| `/static/manual/` | `manual/index.html` | 홈페이지 |
| `/static/manual/introduction/` | `manual/introduction/index.html` | 소개 페이지 |
| `/static/manual/assets/stylesheets/modern/main.e2cf241e.min.css` | `manual/assets/stylesheets/modern/main.e2cf241e.min.css` | CSS 파일 |
| `/static/manual/assets/images/favicon.png` | `manual/assets/images/favicon.png` | 이미지 파일 |

## 주의사항

1. **MIME 타입 설정**: Django의 정적 파일 미들웨어는 자동으로 올바른 MIME 타입을 설정합니다.
2. **캐싱**: CSS/JS 파일명에 해시가 포함되어 있어서 캐싱이 안전합니다.
3. **보안**: 프로덕션에서는 Nginx/Apache를 통해 정적 파일을 서빙하는 것이 권장됩니다.

## 문제 해결

### MIME 타입 오류
- CSS 파일이 `text/html`로 인식되는 경우
- 해결: Django 미들웨어 설정 확인 또는 웹 서버 MIME type 설정 확인

### 404 오류
- 경로 확인: `/static/manual/assets/` (O) vs `/assets/` (X)
- 빌드 후 `fix_assets_path.py` 실행 여부 확인

### 로컬 개발 서버
```bash
# 간단한 테스트를 위해 Python HTTP 서버 사용
cd manual
python3 -m http.server 8000
# http://localhost:8000에서 접근 (경로 수정 불필요)
```
