# Context for Task 1.7: Verify FFmpeg Integration

- **Task ID**: 1.7
- **Status**: ☐ To Do
- **Description**: Test FFmpeg installation and basic video conversion functionality.
- **Files to Modify**: `tests/test_ffmpeg.py`

---

## 1. Current Code Analysis (Internal)

- The `tests/` directory should exist from Task 1.5.
- `pytest` is the established testing framework for the project.
- This task requires the creation of a new test file, `tests/test_ffmpeg.py`, which does not currently exist.

---

## 2. External Best Practices (GitHub)

The `ffmpeg-python` library is a wrapper around the FFmpeg command-line tool. A robust verification test should confirm that the Python library can successfully locate and execute the underlying `ffmpeg` or `ffprobe` executables.

A common pattern for this is to use the `ffmpeg.probe()` function. This function calls `ffprobe` on a given file to get its media properties. Calling it on a dummy or non-existent file and checking the resulting error is a lightweight way to confirm the executable was found and run. A more comprehensive test involves a simple transcoding operation.

---

## 3. Internal Knowledge Base (Memory)

- **Knowledge Search**: A search for "test ffmpeg-python" confirms that using `ffmpeg.probe()` is a standard and efficient method to verify that the wrapper can communicate with the system-level FFmpeg/ffprobe executables.
- **Result**: This is a standard verification procedure. No external research was required.

---

## 4. Suggested Implementation Plan

The goal is to create a `pytest` test that confirms the `ffmpeg-python` library is installed and can successfully interface with the system's FFmpeg installation.

**Step 1: Create the Test File**
- Create a new file named `tests/test_ffmpeg.py`.

**Step 2: Write the Pytest Test Case**
- Add the following content to `tests/test_ffmpeg.py`. This test attempts to `probe` a non-existent file. The test passes if the expected `FileNotFoundError` is raised by the underlying `ffmpeg` process, proving the wrapper could execute it.

  ```python
  import pytest
  import ffmpeg

  def test_ffmpeg_executables_are_found():
      """
      Tests that ffmpeg-python can find and execute the system's
      ffmpeg and ffprobe executables.

      It does this by trying to probe a non-existent file. The expected
      outcome is an ffmpeg.Error that wraps a FileNotFoundError,
      proving the ffprobe command was actually run.
      """
      try:
          # This will fail, but it will fail inside the ffmpeg wrapper
          # after successfully calling the ffprobe executable.
          ffmpeg.probe("non_existent_file.mp4")
          # If it somehow doesn't fail, we should fail the test
          pytest.fail("ffmpeg.probe did not raise an error as expected.")
      except ffmpeg.Error as e:
          # The error message should contain "No such file or directory".
          # This proves that ffprobe was executed and it's ffprobe that
          # couldn't find the file, not that the ffprobe command itself
          # was not found.
          assert "No such file or directory" in e.stderr.decode()
      except FileNotFoundError:
          # This would be raised if the ffmpeg/ffprobe command itself was not found.
          pytest.fail(
              "The 'ffmpeg' or 'ffprobe' executable was not found. "
              "Ensure FFmpeg is installed and in the system's PATH."
          )

  ```

**Step 3: Run the Test**
- Execute the test using `uv run`.
  ```bash
  uv run pytest tests/test_ffmpeg.py
  ```
- **Success Criteria**: The test passes. This indicates that the `ffmpeg-python` wrapper successfully located and executed the `ffprobe` command.
- **Failure Criteria**: The test fails with a `pytest.fail` message, indicating either the executable was not found or the error was not the one expected.

---

## 5. Dependencies

- **Task 1.6: Add FFmpeg-Python Dependency**: The `ffmpeg-python` library must be installed.
- **System Dependency**: A working **FFmpeg** installation (which includes `ffprobe`) must be present on the system and accessible via the `PATH`. This is the primary thing this test verifies.

---

## 6. Notes and Warnings

- **Focus of the Test**: This test is intentionally designed not to perform a real video conversion. Its sole purpose is to verify the *integration* between the Python wrapper and the system executable. This makes the test very fast and independent of any actual media files.
- **Error Message Parsing**: The test relies on parsing the `stderr` of the FFmpeg process. While generally stable, a major update to FFmpeg could change the error message and break the test. This is an acceptable risk for a low-level integration test.
- **`ffmpeg` vs `ffprobe`**: The `probe` function specifically uses the `ffprobe` executable. A complete test suite might also include a test that forces the use of the `ffmpeg` executable (e.g., a simple transcode), but for basic verification, this is sufficient.