# 검색 기능 수정 가이드

## 문제

Material for MkDocs 테마에서 검색 기능이 작동하지 않는 경우:
```
Search is unavailable. Reload the page to try again.
```

## 원인

1. **Assets 경로**: CSS/JS 파일이 `./assets/` 상대 경로로 참조되지만, Django에서 `/static/manual/assets/`로 서빙됨
2. **Search Worker**: 검색 worker 스크립트 경로가 상대 경로로 설정됨
3. **Search Data**: search.json 파일을 `/static/manual/search.json`에서 로드해야 함

## 해결책

### 자동 수정 (권장)

```bash
# 한 번에 모든 작업 수행
python3 build_manual.py
```

이 명령어가 수행하는 작업:
1. ✅ `zensical build` - 문서를 manual 디렉토리로 빌드
2. ✅ `fix_assets_path.py` - 모든 assets 경로를 `/static/manual/assets/`로 수정
3. ✅ `add_search_fix.py` - search.json 로드 경로를 수정하는 JavaScript 추가

### 수동 수정

```bash
# 1단계: 빌드
zensical build

# 2단계: Assets 경로 수정
python3 fix_assets_path.py

# 3단계: Search 경로 수정
python3 add_search_fix.py
```

## 생성된 파일 설명

| 파일 | 설명 |
|-----|------|
| `fix_assets_path.py` | HTML 파일의 assets 경로를 `/static/manual/assets/`로 변환 |
| `add_search_fix.py` | search.json 로드 경로를 `/static/manual/search.json`으로 수정하는 JavaScript 삽입 |
| `build_manual.py` | 위의 모든 작업을 한 번에 수행 |

## 작동 원리

### Assets 경로 수정

**변경 전:**
```html
<link rel="stylesheet" href="./assets/stylesheets/modern/main.e2cf241e.min.css">
```

**변경 후:**
```html
<link rel="stylesheet" href="/static/manual/assets/stylesheets/modern/main.e2cf241e.min.css">
```

### Search 경로 수정

각 HTML 파일의 `</body>` 직전에 다음 스크립트가 추가됩니다:

```javascript
<script>
// Fix search.json path for /static/manual/ serving
(function() {
  const originalFetch = window.fetch;
  window.fetch = function(resource, config) {
    let url = resource;
    if (typeof resource === 'string') {
      if (resource === './search.json' || 
          resource === 'search.json' ||
          resource.endsWith('/search.json')) {
        url = '/static/manual/search.json';
      }
    }
    return originalFetch.call(this, url, config);
  };
})();
</script>
```

## Django 설정

DJANGO_STATIC_SETUP.md를 참고하여 Django 설정을 완료하세요.

**최소 설정:**
```python
# settings.py
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    BASE_DIR / 'manual',
]
```

## 검증

빌드 후 다음을 확인하세요:

```bash
# 1. Assets 경로 확인
grep "/static/manual/assets" manual/index.html

# 2. Search worker 경로 확인
grep '"search":' manual/index.html

# 3. Search fix script 확인
grep "Fix search.json path" manual/index.html
```

## 문제 해결

### 여전히 검색이 작동하지 않는 경우

1. **search.json 파일 확인**
   ```bash
   ls -lh manual/search.json
   ```

2. **Django 정적 파일 서빙 확인**
   ```bash
   curl -I http://localhost:8000/static/manual/search.json
   ```
   - Content-Type이 `application/json`이어야 함

3. **브라우저 개발자 도구 확인**
   - Network 탭에서 search.json 로드 요청 확인
   - Console 탭에서 에러 메시지 확인

### Assets 로드 오류

MIME 타입 오류가 발생하는 경우:
1. Django 미들웨어 설정 확인
2. 웹 서버(Nginx 등)의 MIME type 설정 확인
3. `fix_assets_path.py` 재실행

## 참고사항

- 이 수정사항은 빌드할 때마다 반복해야 합니다
- `build_manual.py`를 사용하면 자동으로 모든 작업이 수행됩니다
- search.json은 Material for MkDocs의 필수 파일입니다
