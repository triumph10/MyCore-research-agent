import argparse
import logging
import os
from datetime import datetime
from pathlib import Path

from researcher import run_research
from report_generator import generate_report

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("researchmate")


def parse_topic():
    """Take the topic from the command line, or ask for it interactively."""
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", nargs="*", help="Research topic")
    args = parser.parse_args()

    topic = " ".join(args.topic).strip()
    return topic or input("\nEnter research topic: ").strip()


def save_report(report, filename):
    """Save locally, and also upload to S3 if REPORT_BUCKET is set."""
    Path("reports").mkdir(exist_ok=True)
    path = Path("reports") / filename
    path.write_text(report, encoding="utf-8")

    bucket = os.getenv("REPORT_BUCKET")
    if bucket:
        import boto3  # only needed on AWS, so local runs work without it

        boto3.client("s3").upload_file(str(path), bucket, f"reports/{filename}")
        log.info("Uploaded to s3://%s/reports/%s", bucket, filename)

    return path


def main():
    log.info("ResearchMate starting")

    research_date = datetime.now().astimezone()

    topic = parse_topic()

    if not topic:
        log.error("Please enter a research topic.")
        return

    log.info("Creating research plan...")

    try:
        sources = run_research(topic)

        if not sources:
            log.warning("No research sources found.")
            return

        log.info("Found %d unique sources.", len(sources))
        log.info("Generating research report...")

        report = generate_report(topic, sources)

        if not report:
            log.error("Report generation returned no content.")
            return

        filename = research_date.strftime("%Y%m%d_%H%M%S") + "_research.md"
        filepath = save_report(report, filename)

        log.info("Research completed!")
        log.info("Research date: %s", research_date.date())
        log.info("Sources used: %d", len(sources))
        log.info("Report saved at: %s", filepath)

        print("\n===== REPORT PREVIEW =====\n")
        print(report[:2500])

    except Exception:
        log.exception("ResearchMate encountered an error")
        raise SystemExit(1)


if __name__ == "__main__":
    main()