# Make a private review copy by hand

[Start here](../README.md) · [Fictional owner's instructions](../examples/OWNER.md)

This path creates a log copy and a scope note. It uses no scripted votes and never uses your answers to generate the scripted site. Start in the directory containing `demo.py`. Use one operator, a private local folder and the same Python interpreter throughout.

## Start

Read the owner card. Leave the supplied ZIP intact. The installer verifies its fixed digest and copies only the exercise inbox.

```sh
python -I -B src/tests/install_workshop.py examples/smooth-functions.zip lesson
python -I -B src/practice.py step lesson
```

Expect `INSTALLED_SYNTHETIC` followed by a JSON receipt with `WAITING`. Exit code 2 is expected during a pending step. Inspect the status and next step together. An `UNVERIFIED` receipt also uses exit code 2 and requires you to stop.

Open **`exercises/lesson/private/worksheet.txt`** with a UTF-8 text editor. Change only the values after the equals signs on lines starting with `>>`. Save, close and run the step command again after each stage. **Reopen the file each time.** The program replaces it after saving the current choices.

1. **Choose.** Two roots share a title. Use the UTC starting time on the card. Enter the root number including the leading `#`.
2. **Confirm.** Compare the branch and its two direct children with the request. Enter `include` to permit body reads for this selection, or `back` to choose again.
3. **Fill rules.** Enter the location, full name, unit and contact with each replacement. Copy only the exact values, omitting descriptive labels. Enter the flagged word by itself. The last field asks whether the owner reports an omitted discussion. Use `yes` for that statement or `unknown` when no statement is available.
4. **Review.** Each group shows the proposed change and its physical copies. Check the context, turn and field. Enter `replace` for an accepted edit or `keep` for a retained term. Use `defer` or a blank to leave a group pending. A `reject` blocks construction while that decision remains in force. A keep decision never overrides a required replacement.

To pause, submit the partial sheet with `step`. Use `python -I -B src/practice.py status lesson` in a new terminal to resume. If a fixed part of the sheet was altered, `python -I -B src/practice.py restore lesson` reconstructs the last saved sheet and **discards unsaved typing**. If the inputs or program changed, use a fresh exercise with another short lowercase name.

## Build and inspect

Once `step` reports `READY`, run both commands.

```sh
python -I -B src/practice.py build lesson
python -I -B src/practice.py check lesson
```

Require `VERIFIED`, exit 0 and `HUMAN_REVIEW` from the current check. Inspect `exercises/lesson/review-copy/SCOPE.md` and the four files under the adjacent `logs/`. Keep the entire exercise directory local. A failed check may move a failed copy into the private folder. Treat any leftover files as unverified. Do not reuse a previous receipt.

## 人工审阅提示

每次编辑 `worksheet.txt` 后都要保存、关闭、再次运行 `step` 并重新打开文件。依次选择含井号的根编号、确认分支、填写任务卡中的实际值、按上下文逐组判断。原始路径从第一个斜杠开始，姓名要包含称谓。暂缓时先提交已完成的部分，再用 `status` 查看进度。只有当前的 `check` 返回成功才可查看日志副本。若使用其他练习名，所有命令和路径均同步替换。
