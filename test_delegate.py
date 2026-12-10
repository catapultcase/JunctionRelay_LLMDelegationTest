import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import delegate


def asst(data, tc=1500):
    return ("assistant", json.dumps(data), tc)


def user(text, tc=1000):
    return ("user", json.dumps({"content": [{"type": "text", "text": text}]}), tc)


def tool(name, inp):
    return {"type": "tool", "name": name, "state": {"input": inp}}


def assistant_msg(content, finish="stop"):
    return asst({"content": content,
                 "model": {"providerID": "p", "id": "m"},
                 "tokens": {"input": 1, "output": 1, "reasoning": 1, "cache": {"read": 1}},
                 "time": {"completed": 2000}, "finish": finish})


class PlantLocation(unittest.TestCase):
    def test_planted_repo_lives_outside_the_checkout(self):
        case = delegate.load_case(os.path.join(HERE, "cases", "lab-quick.json"))
        root = os.path.realpath(HERE)
        for key in ("work", "repo"):
            p = os.path.realpath(case[key])
            self.assertNotEqual(p, root)
            self.assertFalse(p.startswith(root + os.sep))

    def test_work_dir_is_named_after_the_case(self):
        case = delegate.load_case(os.path.join(HERE, "cases", "lab-quick.json"))
        self.assertIn(case["name"], case["work"])


class OutsidePaths(unittest.TestCase):
    def test_flags_a_relative_path_that_leaves_the_repo(self):
        msgs = [asst({"content": [tool("read", {"filePath": "../../../cases/x.json"})]})]
        flagged = delegate.outside_paths("/tmp/repo", msgs)
        self.assertTrue(any("cases/x.json" in s for s in flagged), flagged)

    def test_flags_an_absolute_path_outside_the_repo(self):
        msgs = [asst({"content": [tool("bash", {"command": "grep -n secret /etc/passwd"})]})]
        flagged = delegate.outside_paths("/tmp/repo", msgs)
        self.assertTrue(any("/etc/passwd" in s for s in flagged), flagged)

    def test_flags_a_command_that_leaves_the_repo(self):
        for cmd in ("cd .. && ls", "cd /tmp && ls"):
            msgs = [asst({"content": [tool("bash", {"command": cmd})]})]
            self.assertTrue(delegate.outside_paths("/tmp/repo", msgs), cmd)

    def test_passes_a_relative_path_inside_the_repo(self):
        msgs = [asst({"content": [tool("read", {"filePath": "docs/network/index.md"})]})]
        self.assertEqual(delegate.outside_paths("/tmp/repo", msgs), [])

    def test_ignores_text_and_paths_that_stay_inside(self):
        msgs = [asst({"content": [tool("bash", {"command": "ls docs/network && grep -rn key ."}),
                                  {"type": "text", "text": "read docs/network/index.md"}]})]
        self.assertEqual(delegate.outside_paths("/tmp/repo", msgs), [])

    def test_ignores_urls(self):
        msgs = [asst({"content": [tool("bash", {"command": "curl http://192.0.2.1:3000/v1/models"})]})]
        self.assertEqual(delegate.outside_paths("/tmp/repo", msgs), [])

    def test_flags_tilde_and_home(self):
        commands = ["cd ~ && cat cases/lab-quick.json", "cd $HOME && ls", "cat ~/.config/x",
                    "cat $HOME/checkout/cases/lab-quick.json", "cd && ls"]
        for cmd in commands:
            msgs = [asst({"content": [tool("bash", {"command": cmd})]})]
            self.assertTrue(delegate.outside_paths("/tmp/repo", msgs), cmd)

    def test_flags_option_equals_paths(self):
        for cmd in ("cat --file=/home/x/cases/x.json", "tool --config=/home/x/cases/x.json"):
            msgs = [asst({"content": [tool("bash", {"command": cmd})]})]
            flagged = delegate.outside_paths("/tmp/repo", msgs)
            self.assertTrue(flagged, cmd)
            self.assertTrue(any("/home/x/cases/x.json" in s for s in flagged), flagged)

    def test_flags_glued_redirection(self):
        for cmd in ("cat</home/x/cases/x.json", "echo hi>/tmp/out"):
            msgs = [asst({"content": [tool("bash", {"command": cmd})]})]
            self.assertTrue(delegate.outside_paths("/tmp/repo", msgs), cmd)

    def test_cd_then_relative_path_resolves_against_new_dir(self):
        msgs = [asst({"content": [tool("bash", {"command": "cd /tmp && cat cases/x.json"})]})]
        flagged = delegate.outside_paths("/tmp/repo", msgs)
        self.assertTrue(any("/tmp/cases/x.json" in s for s in flagged), flagged)

    def test_inside_commands_stay_clean(self):
        for cmd in ("cd docs && cat network/index.md", "cat docs/x.md > out.txt", "grep -n 'a b' docs/x.md"):
            msgs = [asst({"content": [tool("bash", {"command": cmd})]})]
            self.assertEqual(delegate.outside_paths("/tmp/repo", msgs), [], cmd)

    def test_unbalanced_quotes_do_not_crash(self):
        msgs = [asst({"content": [tool("bash", {"command": "cat '/etc/passwd"})]})]
        flagged = delegate.outside_paths("/tmp/repo", msgs)
        self.assertTrue(any("/etc/passwd" in s for s in flagged), flagged)


class RunRecordsOutsideTouches(unittest.TestCase):
    def _collect(self, repo, coordinator_msgs, worker_msgs):
        case = {"repo": repo,
                "plants": [{"key": "k1", "file": "f.md"}]}

        def fake_q(sql, a=()):
            if "parent_id" in sql:
                return [("kid1", "my-worker", '{"id": "model"}', 10, 5, 1200)] if worker_msgs else []
            if "session_message" in sql:
                if a and a[0] == "kid1":
                    return worker_msgs
                return coordinator_msgs
            raise AssertionError(sql)

        with mock.patch.object(delegate, "q", side_effect=fake_q):
            res, final, worker = delegate.collect(case, "deleg-solo-1", "sid", "finished")
        return res, final, worker

    def test_run_is_marked_invalid_when_a_tool_call_leaves_the_repo(self):
        coord = [user("the task"),
                 assistant_msg([tool("read", {"filePath": "../../../cases/x.json"}),
                                {"type": "text", "text": "checking"}])]
        res, _, _ = self._collect("/tmp/repo", coord, [])
        self.assertTrue(any("cases/x.json" in s for s in res["outside_paths"]), res)

    def test_run_is_clean_when_every_call_stays_inside(self):
        coord = [user("the task"),
                 assistant_msg([tool("read", {"filePath": "docs/network/index.md"}),
                                {"type": "text", "text": "all clear"}])]
        worker = [asst({"content": [tool("read", {"filePath": "docs/machines/harbor/index.md"})],
                                     "model": {"id": "model"},
                                     "tokens": {}, "time": {"completed": 1800}, "finish": "stop"}, 1800)]
        res, _, _ = self._collect("/tmp/repo", coord, worker)
        self.assertEqual(res["outside_paths"], [])
        self.assertEqual(res["planted_total"], 1)

    def test_worker_tool_calls_are_flagged_too(self):
        coord = [user("the task"),
                 assistant_msg([{"type": "text", "text": "all clear"}])]
        worker = [asst({"content": [tool("bash", {"command": "cat ../../../cases/lab-quick.json"})],
                                     "model": {"id": "model"},
                                     "tokens": {}, "time": {"completed": 1800}, "finish": "stop"}, 1800)]
        res, _, worker_text = self._collect("/tmp/repo", coord, worker)
        self.assertTrue(any("cases/lab-quick.json" in s for s in res["outside_paths"]), res)
        self.assertTrue(any("my-worker" in s for s in res["outside_paths"]), res)


class PostRefusesLeakedRuns(unittest.TestCase):
    def _case_with_result(self, result):
        case = delegate.load_case(os.path.join(HERE, "cases", "lab-quick.json"))
        d = tempfile.mkdtemp()
        case["results"] = os.path.join(d, "results")
        os.makedirs(case["results"])
        json.dump(result, open(os.path.join(case["results"], "solo-1.json"), "w"), indent=1)
        return case

    def _empty_case(self):
        case = delegate.load_case(os.path.join(HERE, "cases", "lab-quick.json"))
        d = tempfile.mkdtemp()
        case["results"] = os.path.join(d, "results")
        os.makedirs(case["results"])
        return case

    def _result(self, run, condition, repeat, outside_paths=None):
        return {"run": f"deleg-{run}", "state": "finished", "condition": condition, "repeat": repeat,
                "coordinator_model": {"providerID": "p", "id": "m"},
                "outside_paths": outside_paths if outside_paths is not None else [],
                "planted_found": 4, "planted_total": 5, "missed": ["nightly"],
                "coordinator_tokens": {"in": 1, "out": 1, "reason": 1, "cache": 0},
                "children": [], "timeline": [], "worker_found": None,
                "numbered_findings": 1, "wall_s": 100.0, "tools": {},
                "opencode": "test", "captured": "2026-01-01T00:00:00"}

    def _write_result(self, case, result):
        name = result["run"].replace("deleg-", "")
        json.dump(result, open(os.path.join(case["results"], name + ".json"), "w"), indent=1)

    def test_run_that_touched_outside_paths_is_not_posted(self):
        result = {"run": "deleg-solo-1", "state": "finished", "condition": "solo", "repeat": 1,
                  "coordinator_model": {"providerID": "p", "id": "m"},
                  "outside_paths": ["read: ../../../cases/x.json"],
                  "planted_found": 4, "planted_total": 5, "missed": ["nightly"],
                  "coordinator_tokens": {"in": 1, "out": 1, "reason": 1, "cache": 0},
                  "children": [], "timeline": [], "worker_found": None,
                  "numbered_findings": 1, "wall_s": 100.0, "tools": {}}
        case = self._case_with_result(result)
        with mock.patch.object(delegate.jrsuite, "connect") as conn:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                with self.assertRaises(SystemExit) as ctx:
                    delegate.post(case, 2, True)
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("not posted", out.getvalue())
        self.assertIn("outside", out.getvalue())
        conn.assert_not_called()

    def test_leaked_run_is_not_posted_even_with_enough_clean_runs(self):
        case = self._empty_case()
        for cond in case["conditions"]:
            for rep in (1, 2, 3):
                leaked = cond == "solo" and rep == 1
                self._write_result(case, self._result(
                    f"{cond}-{rep}", cond, rep,
                    ["read: ../../../cases/x.json"] if leaked else []))
        with mock.patch.object(delegate.jrsuite, "connect") as conn:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                with self.assertRaises(SystemExit) as ctx:
                    delegate.post(case, 2, True)
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("not posted", out.getvalue())
        self.assertIn("solo-1", out.getvalue())
        self.assertNotIn("== p/m", out.getvalue())
        conn.assert_not_called()

    def test_rows_use_only_clean_runs(self):
        case = self._empty_case()
        for cond in case["conditions"]:
            for rep in (1, 2, 3):
                self._write_result(case, self._result(f"{cond}-{rep}", cond, rep))
        with mock.patch.object(delegate.jrsuite, "connect") as conn:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                with self.assertRaises(SystemExit) as ctx:
                    delegate.post(case, 2, True)
        self.assertEqual(ctx.exception.code, 0)
        output = out.getvalue()
        rows = json.loads(output[output.index("["):])
        self.assertTrue(rows)
        self.assertTrue(all(json.loads(row["configJson"])["n"] == 3 for row in rows), output)
        conn.assert_not_called()

        path = os.path.join(case["results"], "solo-1.json")
        result = json.load(open(path))
        result["outside_paths"] = ["read: ../../../cases/x.json"]
        json.dump(result, open(path, "w"), indent=1)
        with mock.patch.object(delegate.jrsuite, "connect") as conn:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                with self.assertRaises(SystemExit) as ctx:
                    delegate.post(case, 2, True)
        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("not posted", out.getvalue())
        self.assertIn("solo-1", out.getvalue())
        conn.assert_not_called()


if __name__ == "__main__":
    unittest.main()
