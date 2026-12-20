# Assignment Submission Portal with Jenkins CI

CSC418 DevOps for Cloud Computing, Assignment 3
Zainab Zafar, FA23-BSE-027

A Flask portal for submitting assignment links. Every push to GitHub is tested
by a Jenkins pipeline that runs on a separate Jenkins Agent. The JSON test
report is archived in Jenkins and sent to a report receiver on the host.

```
GitHub <--poll every minute-- Controller (0 executors) --jobs--> Agent (1 executor)
                                                                   |
                                  host: receiver.py :5001 <--JSON report
```

## Requirements

Windows 11 with Docker Desktop (WSL 2 backend), Python 3.10+ and Git.

## Run the portal and the tests

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py            # http://127.0.0.1:5000
python -m pytest -v
```

Submissions are kept in memory and are cleared when the app restarts.

## Set up Jenkins

1. Start the report receiver on the host, outside Docker, and leave it running:

   ```powershell
   python receiver\receiver.py
   ```

2. In a second terminal, start Jenkins:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\setup.ps1 -RepoUrl https://github.com/<user>/<repo>.git
   ```

3. Open <http://localhost:8027>. The user is `fa23-bse-027` and the generated
   password is in `.env`, which is not committed.

The node and the pipeline job are created from `jenkins/controller/casc.yaml`.
The repository must be public, or Jenkins needs credentials to read it.

| Component | Name | Limits |
|---|---|---|
| Controller container | `fa23-bse-027-jenkins-controller` | 1.5 CPU, 1536 MB |
| Agent container | `fa23-bse-027-jenkins-agent` | 1 CPU, 768 MB |
| Agent node and label | `fa23-bse-027-linux` | 1 executor |
| Pipeline job | `fa23-bse-027-assignment-pipeline` | |
| Controller volume | `fa23-bse-027-jenkins-home` | |
| Agent volume | `fa23-bse-027-agent-workspace` | |
| Network | `fa23-bse-027-jenkins-network` | |

## Pipeline

Checkout, Environment Check, Install Dependencies, Test, Generate Report,
Archive Artifacts, Send Report.

Jenkins polls GitHub every minute, so a push starts a build by itself. A failed
test marks the build FAILED, but the report is still generated, archived and
sent. The receiver saves `received_reports/build-<n>-report.json` and
`received_reports/latest-report.json`.

If the very first build fails before its checkout, polling has no revision to
compare with. Start one build with **Build Now**; polling works after that.

## Useful commands

```powershell
docker stats fa23-bse-027-jenkins-controller fa23-bse-027-jenkins-agent
docker stop fa23-bse-027-jenkins-agent      # new builds wait in the queue
docker start fa23-bse-027-jenkins-agent     # the queued build runs
docker compose down                         # stop; volumes are kept
```
