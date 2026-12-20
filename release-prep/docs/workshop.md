# Make a private review copy by hand

[Start here](../README.md) · [Fictional owner's instructions](../examples/OWNER.md)

This path creates a log copy and a scope note. It uses no scripted votes and never uses your answers to generate the scripted site. Start in the directory containing `demo.py`. Use one operator, a private local folder and the same Python interpreter throughout.

## Start

Read the owner card. Leave the supplied ZIP intact. The installer verifies its fixed digest and copies only the exercise inbox.

```sh
python -I -B src/tests/install_workshop.py examples/smooth-functions.zip lesson
python -I -B src/practice.py step lesson
```

Expect `INSTALLED_SYNTHETIC` followed by a JSON receipt with `WAITING`. Exit code 2 is expected during a pending step. Inspect the status and next step together. An `UNVERIFIED` receipt also uses exit code 2. A `FAIL` receipt uses exit code 1. Both say `STOP`. Many of them come from a typing mistake, so look up the code under [Correct a mistake](#correct-a-mistake) before you give up.

Open **`exercises/lesson/private/worksheet.txt`** with a UTF-8 text editor. Change only the values after the equals signs on lines starting with `>>`. Save, close and run the step command again after each stage. **Reopen the file each time.** The program replaces it after saving the current choices.

1. **Choose.** Two roots share a title. Use the UTC starting time on the card. Enter the root number including the leading `#`.
2. **Confirm.** Compare the branch and its two direct children with the request. Enter `include` to permit body reads for this selection, or `back` to choose again.
3. **Fill rules.** Enter the location, full name, unit and contact with each replacement. Copy only the exact values, omitting descriptive labels. Enter the flagged word by itself. The last field asks whether the owner reports an omitted discussion. Use `yes` for that statement or `unknown` when no statement is available.
4. **Review.** Each group shows the proposed change and its physical copies. Check the context, turn and field. Enter `replace` for an accepted edit or `keep` for a retained term. Use `defer` or a blank to leave a group pending. A `reject` blocks construction while that decision remains in force. A keep decision never overrides a required replacement.

To pause, submit the partial sheet with `step`. Use `python -I -B src/practice.py status lesson` in a new terminal to resume. If a fixed part of the sheet was altered, `python -I -B src/practice.py restore lesson` reconstructs the last saved sheet and **discards unsaved typing**. If the inputs or program changed, use a fresh exercise with another short lowercase name.

## Correct a mistake

Find the code under `reason_codes` in the receipt. If a build failed or was interrupted, first read [If a build stops](#if-a-build-stops). After a successful build, follow [After you build](#after-you-build). The table below covers corrections before a successful build. The sheet keeps your typing except where noted.

| Code | Meaning | What to do |
|---|---|---|
| `UNSAVED` | The sheet has edits that were not submitted. | Run `step`. |
| `DECISIONS` | An answer in stage 4 is not accepted. A change takes `replace` and a term takes `keep`. Either takes `defer`, `reject` or a blank. Use lower case. | Correct the answer and run `step`. |
| `RULES`, `ROOT`, `UNSAFE_PATH`, `AMBIGUOUS`, `OVERLAP` or `TERM_SCOPE`, right after you submit stage 3 | A value may be blank, mistyped, repeated or missing from the records. `UNSAFE_PATH` can also mean that a file or directory failed a safety check. | Compare every value with the card. If you find a typo, correct it and run `step`. If the values are correct and you see `UNSAFE_PATH`, stop and start a fresh exercise in a clean local copy. |
| `FORM_CHANGED` | A fixed part of the sheet was altered. | Run `restore`, which discards unsaved typing, and enter the answers again. |
| `RECORD`, right after you save the sheet | The sheet may not be saved as UTF-8. | Save it again as UTF-8 and run `step`. |
| `NO_COPY` | `check` needs both a copy and its active witness. | If you have never built this exercise, run `build` once `step` reports `READY`. After a failed build, follow [If a build stops](#if-a-build-stops). |
| `BUSY` | Another process may be using this exercise. | Wait two minutes and try again. If `BUSY` returns, remove `exercises/lesson/private/busy` only after confirming that no process, including any background process, is using the exercise and that the folder is empty. If you cannot confirm both, leave it alone and start a fresh exercise with another name. |
| `BAD_ARGUMENTS` | The command or exercise name is mistyped. | Correct it and run the command again. |
| `INTERNAL_ERROR` | The exercise name may be mistyped. The sheet may also be missing or locked by another program. | Correct the name, put the sheet back or close the other program. Then run the command again. |

The values from stage 3 are fixed once stage 4 begins. If a group there shows a wrong value, start a fresh exercise with another name. Do not continue if `STOP` comes with any other code, if a code appears at a different point than the table says, or if it returns after you correct its cause. Treat every copy in that exercise as unverified.

### If a build stops

If `build` fails or is interrupted, treat any files it leaves as unverified. A locked `review-copy/` can remain in place even when `check` reports `NO_COPY`. If the folder remains or a retry reports `OUTPUT_EXISTS`, leave the exercise intact and start again with a new name. Do not rename a pending or held witness to `private/witness.json`.

For example, repeat the [installation and worksheet steps](#start) with `lesson2` in place of `lesson` in every command and path. Only inspect the new copy after both `build` and a separate `check` report `VERIFIED`.

### After you build

After `build` reports `VERIFIED`, leave the sheet alone and run `check`. A saved change makes `check` stop, and that exercise cannot build a second copy. Other worksheet commands now report `OUTPUT_EXISTS`.

If `check` says `STOP`, first rule out `BUSY` and a mistyped command or exercise name. Those leave the copy in place, so correct the cause and run `check` again. After any other code, treat every copy in that exercise as unverified. To rebuild the copy or change a decision, start a fresh exercise with another name.

## Build and inspect

Once `step` reports `READY`, run `build`. Run `check` only if `build` reports `VERIFIED`. Otherwise, see [If a build stops](#if-a-build-stops).

```sh
python -I -B src/practice.py build lesson
python -I -B src/practice.py check lesson
```

Require `VERIFIED`, exit 0 and `HUMAN_REVIEW` from the current check. Inspect `exercises/lesson/review-copy/SCOPE.md` and the four files under the adjacent `logs/`. Keep the entire exercise directory local. If `check` says `STOP`, see [After you build](#after-you-build). A failed check may move a failed copy into the private folder. Treat any leftover files as unverified. Do not reuse a previous receipt.

## 人工审阅提示

每次编辑 `worksheet.txt` 后都要保存、关闭、再次运行 `step` 并重新打开文件。依次选择含井号的根编号、确认分支、填写任务卡中的实际值、按上下文逐组判断。原始路径从第一个斜杠开始，姓名要包含称谓。暂缓时先提交已完成的部分，再用 `status` 查看进度。只有当前的 `check` 返回成功才可查看日志副本。若使用其他练习名，所有命令和路径均同步替换。

**构建失败或中断时**，请将遗留文件全部视为未验证。即使 `check` 返回 `NO_COPY`，被占用的 `review-copy/` 目录也可能仍在原处。如果该目录仍在，或重试时出现 `OUTPUT_EXISTS`，请保留原练习，用新名称重新安装并审阅。例如，将所有命令和路径中的 `lesson` 换成 `lesson2`，从安装步骤重新开始。不要手动把临时或留存的凭据改名为 `private/witness.json`。

看到 `STOP` 时，先在回执的 `reason_codes` 里找到代码。以下对照适用于首次构建成功前的输入纠错。

- `UNSAVED` 表示改动尚未提交，运行 `step` 即可。
- `DECISIONS` 表示第 4 步有答案不被接受。替换组填 `replace`，术语组填 `keep`，两者都可填 `defer`、`reject` 或留空，一律小写。
- 刚提交第 3 步就出现 `RULES`、`ROOT`、`UNSAFE_PATH`、`AMBIGUOUS`、`OVERLAP` 或 `TERM_SCOPE`，可能有值漏填、写错、重复或不在记录中。请逐项对照任务卡，发现填写错误时改正后再运行 `step`。`UNSAFE_PATH` 也可能表示文件或目录未通过安全检查。若填写无误却收到该代码，请停下，在全新解压的本地副本中另建练习。
- `FORM_CHANGED` 表示固定内容被改动。用 `restore` 恢复后重新填写，未提交的输入会丢失。
- 刚保存工作表就出现 `RECORD`，可能是文件没有存成 UTF-8，例如存成了 ANSI。请重新存为 UTF-8，再运行 `step`。
- `NO_COPY` 表示缺少副本或正式核验凭据。如果从未构建过，等 `step` 返回 `READY` 后运行 `build`。如果构建失败过，请先按上面的说明检查遗留目录。
- `BUSY` 表示可能有其他进程正在使用该练习。请等两分钟再试。如果仍报 `BUSY`，请确认没有任何进程（包括后台进程）正在操作该练习，并确认 `exercises/lesson/private/busy` 是空目录后，再删除该目录。如果无法确认这两点，请保留该目录，用新名称另建练习。
- `BAD_ARGUMENTS` 表示命令或练习名写错，改正后重新运行。
- `INTERNAL_ERROR` 可能是练习名写错，也可能是工作表不在原处或被其他程序锁定。排除原因后重新运行。

进入第 4 步后不能再改第 3 步的值，填错时请用新名称另建练习。如果 `STOP` 带有其他代码，代码出现的时机与上面所说不符，或排除原因后再次出现，请停下，并将该练习中的所有副本视为未验证。

`build` 返回 `VERIFIED` 后，请保持工作表不变，单独运行 `check`。改动一旦保存，`check` 就会停下，该练习也不能再次生成副本。只有两条命令都返回 `VERIFIED`，才可查看该副本。

如果 `check` 返回 `STOP`，先排除 `BUSY` 和命令、练习名写错。这几种情况不影响副本，排除后重新运行 `check`。其他情况都应将该练习中的所有副本视为未验证。需要重建副本或更改决定时，请用新名称另建练习。
