# GitHub 업로드 지침

## 1. GitHub에서 새 저장소 생성 후 다음 명령어 실행:

```bash
# GitHub 저장소 URL로 원격 저장소 추가 (YOUR_USERNAME과 REPO_NAME을 실제 값으로 변경)
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# 기본 브랜치를 main으로 설정
git branch -M main

# GitHub에 업로드
git push -u origin main
```

## 2. 예시 (실제 사용자명과 저장소명으로 변경하세요):

```bash
git remote add origin https://github.com/yourusername/sentiment-analysis-platform.git
git branch -M main
git push -u origin main
```

## 3. 인증이 필요한 경우:
- Personal Access Token을 사용하거나
- GitHub Desktop을 사용하거나  
- SSH 키를 설정하세요

## 현재 상태:
✅ Git 저장소 초기화 완료
✅ 모든 파일 커밋 완료
✅ .gitignore 파일 생성 완료

이제 GitHub에서 저장소를 생성하고 위의 명령어를 실행하면 업로드가 완료됩니다.