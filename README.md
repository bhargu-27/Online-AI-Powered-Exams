# CorePrep · PTE Core practice

CorePrep is a local practice app for one learner. It includes 30 full 62-question mock tests, four module tests per set and 19 focused drills per set. The mocks and drills share a bank of 1,860 questions. For a fresh mock, save one entire set for later.

## Extra practice without seeing mock questions

Open **Practice → Extra practice** to pick one of 30 additional sets for each skill. These 630 items are separate from the mock bank. You can turn timing on, leave a draft and resume it later from Results. Names and language patterns recur across sets.

| Skill | Questions per set | Timed minutes | Focus |
| --- | ---: | ---: | --- |
| Speaking | 6 | 8 | All five tasks with two sentence repeats |
| Writing | 3 | 28 | One summary, one formal email and one personal email |
| Reading | 5 | 10 | All five reading formats |
| Listening | 7 | 16 | All seven listening formats including typed blanks and dictation |

**Summaries** and **Emails** open the writing exercises separately. Each mode keeps its own drafts and attempts. Extra speaking and listening use the same offline voice setup as the new mocks. No setup is needed for extra reading or writing.

## New tests 03–30

The first two tests retain the original recordings, questions and IDs. Each additional set has 62 separate prompts, including 35 audio scripts. Sets 03–30 are assembled deterministically from templates and original topic material. No entire question or recording script is copied from 01–02. Similar themes, sentence patterns, answer choices and vocabulary recur. These are independent practice exercises with no official difficulty calibration.

- On Windows close the old server, run **Setup-Mock-Voices.bat** once, then **Start-CorePrep.bat**. Use 64-bit Python 3.11 or 3.12. This uses the same virtual environment as optional feedback. No API key is needed.
- On Mac or Linux run the commands below from the project folder. Skip the first command if the environment exists.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install kokoro-onnx==0.7.0
.venv/bin/python mock_audio.py
./start.sh
```

The one-time setup downloads Python packages and about 120 MB of [Kokoro voice files](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). The server prepares each new recording on first play using one of 12 American and British voices. The exam clock pauses during preparation, which can take a while on older computers. Audio is cached under `~/.coreprep/prompt-voices/cache`. Deleting only this cache with the server stopped frees space without affecting learner recordings. No new HeyGen credits are used. Tests 01–02, reading and writing need no new voice installation.

Choose **Mock tests** to start, resume or review any set. Use the status filters to find unfinished attempts. For module practice, choose the same set number from the question set menu. Save a set for a timed mock by avoiding its corresponding drills.

## Get feedback on a saved Read Aloud attempt

1. Close the old CorePrep server. Update the repository or extract a fresh copy. Use the same computer and operating-system account to retain your attempts.
2. For feedback, use 64-bit Python 3.11 or 3.12. On Windows run **Setup-Feedback.bat** once. It creates a virtual environment, installs the optional packages and downloads the English Whisper base model. Allow internet access for setup.
3. Run **Start-CorePrep.bat**. Under **Results**, open your submitted attempt and select **Check recordings locally**. Expand each question to see the transcript and analysis. In practice, use **Check locally** after saving a recording. Timed mock reviews unlock after submission.
4. For optional AI coaching, open **Settings → Continue with ChatGPT**. Authorize plan use in the browser if eligible. Return to **Results**, open the attempt and choose **Run review**. During practice use **Get instant feedback** and confirm. Keep the server open. Your first transcription can take longer while Whisper loads.

On macOS or Linux run these commands from the app folder.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-feedback.txt
.venv/bin/python -c 'import assessment; assessment.load()'
./start.sh
```

ChatGPT plan review uses [OpenAI's public-client flow](https://developers.openai.com/siwc/token-sharing-open-source) with the first listed model on the account. Only prompts, responses, transcripts and relevant keys go to the model. Plan usage consumes shared limits or enabled credits. [Manage usage](https://chatgpt.com/settings/usage). No API key is needed for this option. Signing out restores any separately configured provider. Always check the confirmation before reviewing.

Sign-in data is stored separately in `~/.coreprep/chatgpt-session.json` under your OS user account. Protect this directory and exclude it from shared backups. Sign out in Settings to clear the active tokens and request revocation. Saved account labels and registrations remain for reconnection. Use a single server and a private computer. Official scores entered in Results stay in browser storage and can be cleared there.

### What the assessment measures

The rules and coaching prompt live in `assessment.py`. Objective marking remains in `review.py`. The reference is the [2026 PTE Core Score Guide](https://www.pearsonpte.com/content/dam/ELL/pte/pearsonpte/pdfs/PTE-Core-Score-Guide-2026.pdf), pages 24–40. This is an independent practice rubric. It has no calibration against Pearson's internal scoring system.

- Read Aloud estimates content from passage length minus minimum word insertions, omissions and substitutions. Common numbers and capitalization are normalized. Repeat Sentence estimates a 0–3 content band using an ordered word alignment, ignoring opening and closing extras and common fillers. One matched word below half is treated as negligible overlap. Always compare the transcript with playback before treating a mismatch as an error.
- Speaking pace uses recognized words between the first and last word timestamps. Gaps at least 0.6 seconds long, repetitions and uncertain words are listening aids. The gap threshold is a practice heuristic. Whisper can omit hesitations. Pronunciation, rhythm and oral fluency require listening and are left unscored.
- AI estimates content for image descriptions, appropriacy for situations and vocabulary for short answers. Writing uses local form checks plus task-specific AI estimates. Full word-count bands are 25–50 for written summaries, 20–30 for spoken summaries and 50–120 for email. The email practice target starts at 80 to encourage development. Word counts and formatting checks are approximate.
- Results show the last five analyzed Read Aloud sessions. Compare like tasks and listen back before drawing conclusions. [Official CLB cutoffs](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/work/after-graduation/eligibility/language-results.html) are shown for comparison with official results only.

## Voice update

Tests 01 and 02 use 70 bundled HeyGen Voice prompts. The app uses 12 speakers across seven English accents, mixed into ordinary practice and mock tests. Listen without advance speaker labels or an accent selector. For new attempts, the app shuffles audio prompts within each task type while keeping the task sequence intact. Each question retains its matching recording, wording and answer key. A replay or resumed attempt uses the same clip. The submitted review identifies the speaker and accent for new attempts.

The original 70 recordings are bundled offline. Practising uses no additional HeyGen credits. Speaking answers remain separate from the prompt audio. No learner recordings were used to create the prompts.

To upgrade, close the earlier server, extract this version into a fresh folder and use the new launcher. Your attempts and microphone recordings remain in the same local database under your home directory. If you configured a model in the previous version, copy your private .env file to the new folder. Old attempts retain their original order and answers and use the upgraded prompt audio.

## Start on Windows

1. Extract the ZIP or clone the repository. Open the folder containing app.py.
2. Run **Start-CorePrep.bat**. The launcher looks for Python 3.9 or later. A current [Python 3 installer](https://www.python.org/downloads/) works if Python is missing.
3. Keep the terminal window open. If your browser does not open, visit **http://127.0.0.1:8765/** in Chrome or Edge.
4. Run **Device check**, play the stereo check tones and allow microphone access. Speak, stop and play back your test. This test clip is temporary.
5. Stop the app with Ctrl+C in the terminal after saving your session.

On macOS or Linux, open a terminal in the extracted folder and run `python3 app.py`. On Windows, `py -3 app.py` also works. If port 8765 is busy, the launcher chooses a free port. Close old tabs and use the new address printed in the terminal. Browser preferences and microphone permission are specific to each address. Saved recordings and results remain in the same local database. No pip packages, JavaScript build, account or network connection are required for ordinary practice. Opening the HTML file directly bypasses the server and will not work.

## Take a test

- **Practice by module** starts a full module. **Question types** starts a focused drill. Choose set 01 or 02 and whether to use a timer. Practice allows replays, new takes and backtracking. Use **End session** to review a partial attempt.
- **Mock tests** offers 30 different forms. Mocks are timed and forward only. They allow a single play and take for each applicable item. Start prompts manually. Use the optional preparation countdown to open the microphone automatically, or start recording yourself. At the recording limit, the clip saves automatically. The timer advances to the next item or module when the applicable time runs out. No unscored introduction is included.
- **Speaking** has 28 questions and 32 minutes. **Writing** has 3 and 28 minutes. **Reading** has 15 and 31 minutes. **Listening** has 16 and 29 minutes. The first two share a 60-minute allocation split into separate clocks. Individual limits are 10 minutes for a written summary, 9 minutes per email and 8 minutes for a spoken summary. Focused drills use practice time budgets. Timing is approximate.
- **Writing** shows a live word count. Aim for 25–50 words in a written summary, 20–30 words in a listening summary and 80–120 words in an email. The email prompt target differs from the wider 50–120 full-credit form band in Pearson's scoring guide.
- **Speaking** supports recording, playback and WAV download after submission. If a microphone is unavailable, import a short browser-decodable audio file within the same time limit. Headphones help prevent feedback. Microphone permissions are managed by the browser and operating system.
- **Save & exit** stops active recording, writes progress and pauses the attempt. Return through **Results**. Keep a single tab open per attempt. Wait for “Saved locally” before leaving, especially after typing or recording.
- **Submit & review** locks answers. Expand each row to see your answer, reference material, prompt transcripts and feedback. A follow-up drill can open the other set. Delete attempts in **Results** using the trash icon.

## How to read feedback

Answer-key tasks receive raw practice points. Multiple selections and highlighted words lose a point per incorrect selection, with a floor of zero. Reordering rewards correct adjacent pairs. Dictation counts correct words with repeat counts capped at the reference count. Unanswered key-based tasks earn zero. For learning purposes, dictation ignores punctuation and capitalization and checks order separately.

Free responses are separate from these points. Offline checks include writing length, basic format, repeated source phrases, recording duration and sound level. Use the sample answers and chart notes to assess content. The sound detector does not measure pronunciation. Model coaching is optional. This is independent practice with synthesized voices, simulated timing and original material. It does not provide official PTE scores or CLB predictions.

## Alternative setup with your own API or local server

The Python backend can call a local or hosted Chat Completions compatible service. Model weights, subscriptions and API keys are not included. Existing submitted attempts can be reviewed after configuration. Confirm the destination before sending any private answers. Hosted services may charge per request.

### Separately billed OpenAI API

Copy `.env.example` to `.env` beside `app.py`. On Windows, run `copy .env.example .env` and then `notepad .env` in Command Prompt. On macOS or Linux, run `cp .env.example .env` and open the copy in a text editor. If you already have a private configuration, edit it directly.

Paste your [OpenAI API key](https://platform.openai.com/api-keys) after `REVIEW_API_KEY=` in the private copy only. The template selects `gpt-5.4-mini` for feedback and `gpt-transcribe` for speaking recordings. Clear `STT_MODEL` for text-only feedback. Restart the app, open a submitted attempt under **Results**, then select **Run review** and confirm. API charges may apply. Leave the key blank for offline practice.

### Other providers

1. Run your model server, or choose a trusted provider. Copy `.env.example` to a file named `.env` beside `app.py`. In Windows Command Prompt use `copy .env.example .env`, then `notepad .env`. Do not use an extra .txt extension.
2. Set the base URL including any API prefix, the exact model name served at that address and any required key. The app appends `/chat/completions`. Use HTTPS for a remote provider. Plain HTTP is supported for loopback addresses. Example for a local server, replacing the model name with the ID that server exposes.

       REVIEW_BASE_URL=http://127.0.0.1:1234/v1
       REVIEW_MODEL=your-loaded-model-id
       REVIEW_API_KEY=

3. To include speaking content, configure a service that accepts multipart WAV uploads at `/audio/transcriptions` and returns a JSON object with a text field. For example, if you have a compatible speech server on port 8000, set the following fields.

       STT_BASE_URL=http://127.0.0.1:8000/v1
       STT_MODEL=your-transcription-model-id
       STT_API_KEY=

   A blank STT_MODEL disables transcription. A blank STT_BASE_URL uses REVIEW_BASE_URL. A separate endpoint needs its own key if required. The review key is reused only for identical base URLs. Environment variables override file values.
4. Restart CorePrep and check the gear menu. Open **Results**, review a submitted attempt, choose **Run review** and confirm. This is the only action that starts model requests. Only non-quiet recordings go to the configured transcription service. The text model receives their transcripts and relevant prompts, answers and keys for written or missed responses. Correct key-based answers and skipped questions are excluded. The model receives no raw audio through the chat endpoint. Speech feedback concerns content, not pronunciation or fluency.
5. Keep the server open while the background job runs. Feedback is saved per response, in batches of up to four. A full test can involve many provider requests. If the service fails, check both servers and keys, restart if needed, then retry from the report. Previously saved coaching is retained. Your saved results remain available if the model is offline.

The adapter in **review.py** expects a chat completion whose message content is a JSON object mapping question IDs to feedback and trait objects (legacy feedback strings also work). To use a different protocol, adapt the model_review and transcribe functions. Treat AI comments as suggestions and check them against the task.

## Local data and maintenance

The app binds to 127.0.0.1. The local exam database has no access controls within the app, so use a private computer. The local SQLite file is **%USERPROFILE%\\.coreprep\\practice.sqlite3** on Windows or **~/.coreprep/practice.sqlite3** on macOS and Linux. It contains answers, mono 16 kHz WAV clips, transcripts and results. It is not encrypted by the app. Stop CorePrep before backing it up. Deleting the extracted app folder does not erase this database. Protect the database and .env file. Local deletion cannot remove copies already shared with a model provider.

- **app.py** serves the API, stores attempts and runs model jobs. **questions.py** indexes all forms. **extra_forms.py** and **mock_topics.py** define the new questions and grading references. Keep existing question IDs stable for saved attempts.
- **static/** contains the browser UI, font, artwork and 70 offline MP3 prompts. The prompts were synthesized with HeyGen Voice 1. The speaker assignments in voices.json are used in the submitted review. Inter is bundled under the SIL Open Font License in static/Inter-LICENSE.txt.
- Run `python -m unittest -v` from the project root for isolated backend checks. These use temporary storage and simulated model providers. No real credentials are needed.

## Format references

[Pearson Speaking and Writing](https://www.pearsonpte.com/pte-core/test-format/speaking-writing/) · [Reading](https://www.pearsonpte.com/pte-core/test-format/reading/) · [Listening](https://www.pearsonpte.com/pte-core/test-format/listening/) · [2026 score guide](https://www.pearsonpte.com/content/dam/ELL/pte/pearsonpte/pdfs/PTE-Core-Score-Guide-2026.pdf)

CorePrep is independent of Pearson. All practice items are original.
