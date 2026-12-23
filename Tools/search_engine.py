import re
import requests
from html import unescape
from html.parser import HTMLParser


class SearchTextParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.text = []

    def handle_data(self, data):
        if data.strip():
            self.text.append(data.strip())


class AerialSearchEngine:

    def __init__(self, timeout=15):
        self.timeout = timeout
        self.session = requests.Session()

        self.session.headers.update({
            "User-Agent": "AERIAL-AI/0.2 (personal research assistant)"
        })

        self.wikipedia_endpoint = (
            "https://en.wikipedia.org/w/api.php"
        )

        self.stack_endpoint = (
            "https://api.stackexchange.com/2.3/search/advanced"
        )


    def clean_text(self, html, max_length=350):

        parser = SearchTextParser()
        parser.feed(html)

        text = unescape(" ".join(parser.text))

        # Normalize whitespace.
        text = " ".join(text.split())

        # Remove excessive length without cutting mid-word.
        if len(text) > max_length:

            shortened = text[:max_length].rsplit(" ", 1)[0]
            text = shortened + "..."

        return text



    def rank_results(self, query, results):

        stop_words = {
            "the", "is", "and", "of", "a", "an",
            "to", "in", "on", "for", "with", "how",
            "what", "why", "when", "where", "can",
            "does", "do", "are", "was", "were",
            "work", "works", "working", "explain",
            "describe", "tell", "me", "about"
        }

        def normalize(text):

            words = re.findall(
                r"\b[a-zA-Z0-9]+\b",
                text.lower()
            )

            normalized = []

            for word in words:

                if word in ("sensors", "sensor"):
                    word = "sensor"

                elif word in ("encoders", "encoder"):
                    word = "encoder"

                elif word in ("robots", "robotic", "robotics"):
                    word = "robot"

                normalized.append(word)

            return normalized

        query_words = set(normalize(query)) - stop_words

        if not query_words:
            return results

        for item in results:

            title_words = set(
                normalize(item.get("title", ""))
            )

            snippet_words = set(
                normalize(item.get("snippet", ""))
            )

            title_matches = query_words & title_words
            snippet_matches = query_words & snippet_words

            score = 0

            # Titles are stronger evidence of topic relevance.
            score += len(title_matches) * 12

            # Snippets provide supporting evidence.
            score += len(snippet_matches) * 3

            # Reward titles covering most of the query.
            title_coverage = (
                len(title_matches) / len(query_words)
            )

            score += int(title_coverage * 20)

            # Reward complete topic matches in the title.
            if query_words.issubset(title_words):
                score += 25

            # Reward complete topic matches in the content.
            if query_words.issubset(snippet_words):
                score += 15

            # Small preference for useful Stack Exchange answers.
            if item.get("accepted_answer"):
                score += 4

            score += min(
                item.get("answer_score", 0),
                10
            )

            item["relevance"] = score

        return sorted(
            results,
            key=lambda item: item["relevance"],
            reverse=True
        )


    def search_wikipedia(self, query, limit):

        response = self.session.get(
            self.wikipedia_endpoint,
            params={
                "action": "query",
                "list": "search",
                "srsearch": query,
                "format": "json",
                "srlimit": limit
            },
            timeout=self.timeout
        )

        response.raise_for_status()
        data = response.json()

        search_items = data.get(
            "query", {}
        ).get("search", [])

        if not search_items:
            return []

        page_ids = [
            str(item["pageid"])
            for item in search_items
        ]

        extract_response = self.session.get(
            self.wikipedia_endpoint,
            params={
                "action": "query",
                "pageids": "|".join(page_ids),
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
                "format": "json"
            },
            timeout=self.timeout
        )

        extract_response.raise_for_status()

        pages = extract_response.json().get(
            "query", {}
        ).get("pages", {})

        results = []

        for item in search_items:

            page = pages.get(
                str(item["pageid"]), {}
            )

            article_text = page.get("extract", "")

            if not article_text:
                article_text = self.clean_text(
                    item.get("snippet", "")
                )

            results.append({
                "title": item["title"],
                "snippet": self.clean_text(
                    article_text,
                    max_length=1000
                ),
                "url": (
                    "https://en.wikipedia.org/?curid="
                    + str(item["pageid"])
                ),
                "source": "Wikipedia"
            })

        return results


    def search_stackexchange(self, query, limit):

        response = self.session.get(
            self.stack_endpoint,
            params={
                "order": "desc",
                "sort": "relevance",
                "q": query,
                "site": "robotics",
                "pagesize": limit,
                "filter": "default"
            },
            timeout=self.timeout
        )

        response.raise_for_status()

        questions = response.json().get("items", [])

        question_map = {
            item["question_id"]: item
            for item in questions
            if item.get("question_id")
        }

        if not question_map:
            return []

        question_ids = ";".join(
            str(question_id)
            for question_id in question_map
        )

        answer_response = self.session.get(
            f"https://api.stackexchange.com/2.3/questions/{question_ids}/answers",
            params={
                "order": "desc",
                "sort": "votes",
                "site": "robotics",
                "filter": "withbody",
                "pagesize": 100
            },
            timeout=self.timeout
        )

        answer_response.raise_for_status()

        answers = answer_response.json().get("items", [])

        answers_by_question = {}

        for answer in answers:

            question_id = answer.get("question_id")

            if question_id not in question_map:
                continue

            answers_by_question.setdefault(
                question_id, []
            ).append(answer)

        results = []

        for question_id, question in question_map.items():

            question_answers = answers_by_question.get(
                question_id, []
            )

            question_answers.sort(
                key=lambda answer: (
                    answer.get("is_accepted", False),
                    answer.get("score", 0)
                ),
                reverse=True
            )

            for answer in question_answers[:2]:

                answer_text = self.clean_text(
                    answer.get("body", ""),
                    max_length=1000
                )

                if not answer_text:
                    continue

                results.append({
                    "title": question.get(
                        "title", "Robotics question"
                    ),
                    "snippet": answer_text,
                    "url": question.get("link", ""),
                    "source": "Stack Exchange Robotics",
                    "answer_score": answer.get("score", 0),
                    "accepted_answer": answer.get(
                        "is_accepted", False
                    )
                })

        return results

    def search(self, query, limit=5):

        query = query.strip()

        if not query:
            return {
                "error": "Please provide a search query."
            }

        limit = max(1, min(int(limit), 10))

        results = []
        errors = []

        providers = [
            ("Wikipedia", self.search_wikipedia),
            ("Stack Exchange", self.search_stackexchange)
        ]

        for name, provider in providers:

            try:
                results.extend(
                    provider(query, limit)
                )

            except (
                requests.RequestException,
                ValueError,
                KeyError
            ) as error:

                errors.append(
                    f"{name}: {error}"
                )

        if not results and errors:
            return {
                "error": "; ".join(errors)
            }

        if not results:
            return {"results": []}

        unique_results = []
        seen_urls = set()

        for item in results:

            if item["url"] not in seen_urls:
                seen_urls.add(item["url"])
                unique_results.append(item)

        ranked_results = self.rank_results(
            query,
            unique_results
        )

        return {
            "results": ranked_results,
            "errors": errors
        }


    def synthesize(self, query, results, max_sentences=5):

        if not query.strip():
            return {
                "answer": "Please provide a question.",
                "evidence": []
            }

        if not results:
            return {
                "answer": "No retrieved information is available.",
                "evidence": []
            }

        stop_words = {
            "the", "is", "and", "of", "a", "an",
            "to", "in", "on", "for", "with", "how",
            "what", "why", "when", "where", "can",
            "does", "do", "are", "was", "were",
            "work", "works", "working", "explain",
            "describe", "tell", "me", "about"
        }

        def tokenize(text):

            words = re.findall(
                r"\b[a-zA-Z0-9]+\b",
                text.lower()
            )

            normalized = []

            for word in words:
                if word in ["robotics", "robotic", "robots"]:
                    word = "robot"
                elif word == "sensors":
                    word = "sensor"

                normalized.append(word)

            return set(normalized)

        query_words = tokenize(query) - stop_words

        if not query_words:
            return {
                "answer": "The question does not contain enough meaningful search terms.",
                "evidence": []
            }

        required_matches = 2 if len(query_words) >= 2 else 1

        candidates = []
        seen_sentences = set()

        for result_index, item in enumerate(results, 1):

            snippet = item.get("snippet", "")
            title_words = tokenize(item.get("title", ""))

            sentences = re.split(
                r"(?<=[.!?])\s+",
                snippet
            )

            for sentence in sentences:

                sentence = sentence.strip()

                if len(sentence) < 20:
                    continue

                sentence_words = tokenize(sentence)
                matches = query_words & sentence_words

                if len(matches) < required_matches:
                    continue

                normalized = " ".join(
                    sentence.lower().split()
                )

                if normalized in seen_sentences:
                    continue

                score = len(matches) * 10
                score += len(query_words & title_words) * 3

                if query_words.issubset(sentence_words):
                    score += 10

                candidates.append({
                    "sentence": sentence,
                    "score": score,
                    "source": item.get("source", "Unknown"),
                    "title": item.get("title", "Untitled"),
                    "url": item.get("url", ""),
                    "result_index": result_index
                })

                seen_sentences.add(normalized)

        candidates.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        evidence = []
        seen_urls = set()

        for item in candidates:

            url = item["url"]

            if url and url in seen_urls:
                continue

            evidence.append({
                "id": len(evidence) + 1,
                "text": item["sentence"],
                "source": item["source"],
                "title": item["title"],
                "url": url
            })

            if url:
                seen_urls.add(url)

            if len(evidence) >= max_sentences:
                break

        if not evidence:
            answer = (
                "I couldn't find sufficiently relevant evidence "
                "to answer this question. Try a more specific "
                "search or different wording."
            )

        else:
            lines = [
                "Evidence summary:",
                ""
            ]

            for item in evidence:
                lines.append(
                    f"[{item['id']}] {item['text']}"
                )

            answer = "\n".join(lines)

        return {
            "answer": answer,
            "evidence": evidence
        }

    def close(self):
        self.session.close()
