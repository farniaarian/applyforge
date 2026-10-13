"""
Universal GitHub Profiler & Code Inspector (Async)
استخراج خودکار مخازن، زبان‌ها، تکنولوژی‌ها و دستاوردهای فنی از GitHub API
"""
import httpx
from typing import Dict, Any, Optional

async def inspect_github_profile(username_or_url: str) -> Optional[Dict[str, Any]]:
    if not username_or_url:
        return None
        
    username = username_or_url.strip().rstrip("/").split("/")[-1]
    if not username:
        return None

    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "ApplyForge-Profiler/1.0"
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            # ۱. دریافت اطلاعات کلی کاربر
            user_res = await client.get(f"https://api.github.com/users/{username}", headers=headers)
            if user_res.status_code != 200:
                return {
                    "username": username,
                    "available": False,
                    "message": f"پروفایل گیت‌هاب با نام کاربری {username} یافت نشد یا دسترسی عمومی ندارد."
                }
            
            user_data = user_res.json()
            
            # ۲. دریافت لیست مخازن عمومی
            repos_res = await client.get(
                f"https://api.github.com/users/{username}/repos?sort=pushed&per_page=50",
                headers=headers
            )
            repos = repos_res.json() if repos_res.status_code == 200 else []

            # آنالیز زبان‌ها و مخازن برتر
            languages_count = {}
            total_stars = 0
            featured_repos = []

            for r in repos:
                if not r.get("fork"):  # مخازن اصلی ساخته‌شده توسط خود کاربر
                    lang = r.get("language")
                    if lang:
                        languages_count[lang] = languages_count.get(lang, 0) + 1
                    
                    stars = r.get("stargazers_count", 0)
                    total_stars += stars

                    featured_repos.append({
                        "name": r.get("name"),
                        "description": r.get("description") or "بدون توضیحات",
                        "language": lang or "مختلط",
                        "stars": stars,
                        "url": r.get("html_url"),
                        "topics": r.get("topics", [])
                    })

            # مرتب‌سازی مخازن بر اساس ستاره یا به‌روزرسانی
            featured_repos.sort(key=lambda x: x["stars"], reverse=True)

            return {
                "available": True,
                "username": username,
                "name": user_data.get("name") or username,
                "bio": user_data.get("bio") or "",
                "public_repos_count": user_data.get("public_repos", 0),
                "followers": user_data.get("followers", 0),
                "total_stars": total_stars,
                "top_languages": sorted(languages_count.keys(), key=lambda k: languages_count[k], reverse=True)[:5],
                "featured_repos": featured_repos[:6]
            }

        except Exception as e:
            return {
                "available": False,
                "username": username,
                "message": f"خطا در ارتباط با GitHub API: {str(e)}"
            }
