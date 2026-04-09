import subprocess


def run_step(step_name, command):
    print(f"\n==============================")
    print(f"STEP: {step_name}")
    print(f"RUN : {command}")
    print(f"==============================\n")

    result = subprocess.run(command, shell=True)

    if result.returncode != 0:
        raise RuntimeError(f"FAILED at step: {step_name}")


def main():
    run_step("Generate Synthetic Data", "python src/generate_data.py")
    run_step("Ingest CSV into SQLite", "python src/ingest.py")
    run_step("Clean + Validate Data", "python src/clean.py")
    run_step("Compute KPIs", "python src/kpis.py")
    run_step("Generate Charts", "python src/charts.py")
    run_step("Generate AI Executive Summary", "python src/ai_summary.py")
    run_step("Build HTML Report", "python src/report_builder.py")
    run_step("Export PDF Report", "python src/export_pdf.py")

    print("\n✅ PIPELINE COMPLETED SUCCESSFULLY")
    print("Outputs generated:")
    print("- reports/output/report.html")
    print("- reports/output/report.pdf")
    print("- reports/output/charts/*.png")


if __name__ == "__main__":
    main()