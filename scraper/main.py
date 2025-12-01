import hashlib
import os

from flask import Flask, jsonify, request
from serpapi.google_search import GoogleSearch

app = Flask(__name__)


@app.route("/scrape/google-jobs", methods=["POST"])
def scrape_google_jobs():
    data = request.json

    api_key = data.get("api_key") or os.getenv("SERPAPI_KEY")
    keyword = data.get("keyword", "data scientist")
    location = data.get("location", "Paris, France")
    target_max_jobs = data.get("max_jobs", 10)

    if not api_key:
        return jsonify({"error": "No API key"}), 400

    all_jobs = []
    next_page_token = None
    page_count = 0

    try:
        while len(all_jobs) < target_max_jobs and page_count < 5:

            print(
                f"--- Getting jobs from new page {page_count + 1} (Current jobs length: {len(all_jobs)}) ---"
            )

            params = {
                "engine": "google_jobs",
                "api_key": api_key,
                "q": f"{keyword} {location}",
                "hl": "fr",
                "gl": "fr",
            }

            if next_page_token:
                params["next_page_token"] = next_page_token

            search = GoogleSearch(params)
            results = search.get_dict()

            if "error" in results:
                print(f"Erreur SerpApi: {results['error']}")
                break

            jobs_results = results.get("jobs_results", [])

            if not jobs_results:
                break

            for job in jobs_results:
                m = hashlib.md5()
                string_to_encode = (
                    job.get("title", "")
                    + job.get("company_name", "")
                    + job.get("location", "")
                )
                m.update(string_to_encode.encode("utf-8"))

                job_data = {
                    "id": str(int(m.hexdigest(), 16))[0:12],
                    "title": job.get("title", ""),
                    "company": job.get("company_name", ""),
                    "location": job.get("location", ""),
                    "url": job.get("share_link", ""),
                    "description": job.get("description", ""),
                    "scrapping_date": results.get("search_metadata", {}).get(
                        "processed_at", ""
                    ),
                    "posted_at": job.get("detected_extensions", {}).get(
                        "posted_at", ""
                    ),
                    "thumbnail": job.get("thumbnail", ""),
                }

                all_jobs.append(job_data)

                if len(all_jobs) >= target_max_jobs:
                    break

            pagination = results.get("serpapi_pagination", {})
            if "next_page_token" in pagination and len(all_jobs) < target_max_jobs:
                next_page_token = pagination["next_page_token"]
                page_count += 1
            else:
                break

        print(f"Completed : {len(all_jobs)} jobs scrapped in total.")

        return jsonify(
            {
                "jobs": all_jobs,
                "total_jobs": len(all_jobs),
                "pages_scraped": page_count + 1,
            }
        )

    except Exception as e:
        print(f"Critical error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
