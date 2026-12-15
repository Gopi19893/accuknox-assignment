import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

MOCK_DATA = [
    {"student": "Aarav", "score": 88},
    {"student": "Priya", "score": 94},
    {"student": "Rohan", "score": 76},
    {"student": "Sneha", "score": 82},
    {"student": "Kabir", "score": 91},
    {"student": "Ananya", "score": 69},
]


class MockScoresHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(MOCK_DATA).encode("utf-8"))

    def log_message(self, format, *args):
        pass


def start_mock_api(port: int = 8765) -> HTTPServer:
    server = HTTPServer(("127.0.0.1", port), MockScoresHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def fetch_scores(api_url: str) -> list[dict]:
    """Fetch student test scores from the REST API."""
    with urllib.request.urlopen(api_url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def calculate_average(records: list[dict]) -> float:
    """Compute the mean test score."""
    return sum(item["score"] for item in records) / len(records) if records else 0.0


def save_svg_bar_chart(
    records: list[dict],
    avg_score: float,
    output_file: str = "student_scores_chart.svg",
) -> None:
    """Generate a clean SVG bar chart with an average reference line."""
    width, height = 700, 420
    margin_left, margin_bottom, chart_h = 60, 60, 280
    bar_width, gap = 65, 30
    max_score = 100

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" style="background:#fff;font-family:Arial,sans-serif">',
        f'<text x="{width // 2}" y="35" text-anchor="middle" font-size="18" font-weight="bold">Student Test Scores (Average: {avg_score:.2f})</text>',
        f'<line x1="{margin_left}" y1="{height - margin_bottom}" x2="{width - 30}" y2="{height - margin_bottom}" stroke="#333" stroke-width="2"/>',
        f'<line x1="{margin_left}" y1="{height - margin_bottom - chart_h}" x2="{margin_left}" y2="{height - margin_bottom}" stroke="#333" stroke-width="2"/>',
    ]

    for i, item in enumerate(records):
        x = margin_left + 30 + i * (bar_width + gap)
        bar_h = (item["score"] / max_score) * chart_h
        y = height - margin_bottom - bar_h
        svg.append(f'<rect x="{x}" y="{y:.1f}" width="{bar_width}" height="{bar_h:.1f}" fill="#4C78A8" rx="3"/>')
        svg.append(f'<text x="{x + bar_width / 2}" y="{y - 6:.1f}" text-anchor="middle" font-size="12" font-weight="bold">{item["score"]}</text>')
        svg.append(f'<text x="{x + bar_width / 2}" y="{height - margin_bottom + 20}" text-anchor="middle" font-size="12">{item["student"]}</text>')

    avg_y = height - margin_bottom - (avg_score / max_score) * chart_h
    svg.append(f'<line x1="{margin_left}" y1="{avg_y:.1f}" x2="{width - 30}" y2="{avg_y:.1f}" stroke="#E45756" stroke-width="2" stroke-dasharray="6,4"/>')
    svg.append(f'<text x="{width - 35}" y="{avg_y - 6:.1f}" text-anchor="end" font-size="12" fill="#E45756" font-weight="bold">Avg: {avg_score:.2f}</text>')
    svg.append("</svg>")

    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(svg))
    print(f"Bar chart saved to {output_file}")


if __name__ == "__main__":
    server = start_mock_api()
    try:
        data = fetch_scores("http://127.0.0.1:8765/scores")
        average = calculate_average(data)
        print(f"Fetched {len(data)} records. Average Score: {average:.2f}\n")
        for item in data:
            bar = "█" * (item["score"] // 5)
            print(f"{item['student']:<8} | {bar} {item['score']}")
        print()
        save_svg_bar_chart(data, average)
    finally:
        server.shutdown()