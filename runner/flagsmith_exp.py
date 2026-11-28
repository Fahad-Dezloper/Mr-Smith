"""Flagsmith side of Mr. Smith: set up the project once, then one experiment per comparison.

Each comparison gets its own multivariate flag whose value IS the site URL:
control = site A, variant = site B. Flagsmith's experiment (audience: the
ai_agents segment, 50/50) decides which site each agent visits. We record the
exposure and the four metrics with Flagsmith's events API, exactly like the
JS SDK does, and read Flagsmith's own verdict at the end.
"""
from __future__ import annotations

import json
import secrets
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
CREDS = ROOT / "setup" / "credentials.local.json"
CONFIG = ROOT / "runner" / "config.local.json"

METRICS = [
    {"name": "Agent LLM tokens", "aggregation": "mean", "direction": "down", "event": "agent_tokens", "expected": "decrease", "key": "tokens"},
    {"name": "Agent steps to purchase", "aggregation": "mean", "direction": "down", "event": "agent_steps", "expected": "decrease", "key": "steps"},
    {"name": "Task completed", "aggregation": "occurrence", "direction": "up", "event": "task_completed", "expected": "increase", "key": "finished"},
    {"name": "Time to purchase (ms)", "aggregation": "mean", "direction": "down", "event": "time_to_purchase_ms", "expected": "decrease", "key": "time"},
]


KEYS = ["control", "site_b", "site_c", "site_d"]  # Flagsmith variant keys, one per site


def _list(d):
    return d if isinstance(d, list) else d.get("results", [])


class Flagsmith:
    def __init__(self, base: str = "http://localhost:8000"):
        self.base = base.rstrip("/")
        self.api = self.base + "/api/v1/"
        self.http = httpx.Client(timeout=30)
        self.token = None

    # ---------- admin API ----------
    def call(self, method: str, path: str, body=None):
        h = {"Authorization": f"Token {self.token}"} if self.token else {}
        r = self.http.request(method, self.api + path, json=body, headers=h)
        if r.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> {r.status_code} {r.text[:300]}")
        return r.json() if r.content else None

    def alive(self) -> bool:
        try:
            return self.http.get(self.base + "/health", timeout=3).status_code == 200
        except httpx.HTTPError:
            return False

    def login(self):
        if not CREDS.exists():  # first run: a local test admin, gitignored
            CREDS.write_text(json.dumps({"email": "admin@example.test", "password": secrets.token_urlsafe(16)}))
        c = json.loads(CREDS.read_text())
        try:
            self.token = self.call("POST", "auth/login/", {"email": c["email"], "password": c["password"]})["key"]
        except RuntimeError:
            self.token = self.call("POST", "auth/users/", {"email": c["email"], "password": c["password"], "re_password": c["password"],
                                                          "first_name": "Mr", "last_name": "Smith"})["key"]

    def setup_base(self):
        """Project, environment, ai_agents segment, warehouse and the 4 metrics. Safe to re-run."""
        self.login()
        org = next((o for o in _list(self.call("GET", "organisations/")) if o["name"] == "Agent AB"), None) \
            or self.call("POST", "organisations/", {"name": "Agent AB"})
        proj = next((p for p in _list(self.call("GET", f"projects/?organisation={org['id']}")) if p["name"] == "Toggle Supply Co."), None) \
            or self.call("POST", "projects/", {"name": "Toggle Supply Co.", "organisation": org["id"]})
        env = next((e for e in _list(self.call("GET", f"environments/?project={proj['id']}")) if e["name"] == "Production"), None) \
            or self.call("POST", "environments/", {"name": "Production", "project": proj["id"]})
        self.project, self.env_key = proj["id"], env["api_key"]
        seg = next((s for s in _list(self.call("GET", f"projects/{proj['id']}/segments/")) if s["name"] == "ai_agents"), None)
        if not seg:
            seg = self.call("POST", f"projects/{proj['id']}/segments/", {
                "name": "ai_agents", "description": "Visitors detected as AI agents", "project": proj["id"],
                "rules": [{"type": "ALL", "rules": [{"type": "ANY", "rules": [], "conditions": [
                    {"property": "actor", "operator": "EQUAL", "value": "agent"}]}], "conditions": []}]})
        self.segment = seg["id"]
        if not _list(self.call("GET", f"environments/{self.env_key}/warehouse-connections/")):
            self.call("POST", f"environments/{self.env_key}/warehouse-connections/",
                      {"warehouse_type": "postgres", "config": {"source": "flagsmith_database"}})
        have = _list(self.call("GET", f"environments/{self.env_key}/experiment-metrics/"))
        self.metric_ids = {}
        for m in METRICS:
            found = next((x for x in have if x["name"] == m["name"]), None) or self.call(
                "POST", f"environments/{self.env_key}/experiment-metrics/",
                {"name": m["name"], "aggregation": m["aggregation"], "direction": m["direction"], "definition": {"version": 1, "event": m["event"]}})
            self.metric_ids[m["key"]] = found["id"]
        if not CONFIG.exists():
            CONFIG.write_text(json.dumps({"envKey": self.env_key}))

    def start_experiment(self, tag: str, urls: list[str], task: str) -> dict:
        """A new flag (value = the URL to visit) and a running experiment for agents only.
        The first URL is the control; every other URL is a variant with an equal share."""
        name = f"mr_smith_{tag}"
        self.urls = urls
        f = self.call("POST", f"projects/{self.project}/features/", {
            "name": name, "type": "MULTIVARIATE", "initial_value": urls[0], "default_enabled": True,
            "description": "Mr. Smith: which site agents visit. " + "  ".join(f"{KEYS[i]} = {u}" for i, u in enumerate(urls)),
            "multivariate_options": [{"type": "unicode", "string_value": u, "default_percentage_allocation": 0} for u in urls[1:]]})
        opts = _list(self.call("GET", f"projects/{self.project}/features/{f['id']}/mv-options/"))
        share = 100 // len(urls)
        mv = []
        for opt in opts:
            key = KEYS[urls.index(opt["string_value"])]
            if opt.get("key") != key:  # nested create drops `key`; PUT the full object (Flagsmith bug we found)
                body = {k: v for k, v in opt.items() if k not in ("id", "uuid")}
                opt = self.call("PUT", f"projects/{self.project}/features/{f['id']}/mv-options/{opt['id']}/", {**body, "feature": f["id"], "key": key})
            mv.append({"multivariate_feature_option": opt["id"], "percentage_allocation": share})
        exp = self.call("POST", f"environments/{self.env_key}/experiments/", {
            "feature": f["id"], "name": f"Mr. Smith {tag}",
            "hypothesis": f"Agents doing this task finish more often, with fewer tokens and steps, on one of these sites. Task: {task}"[:1000],
            "metrics": [{"metric": self.metric_ids[m["key"]], "expected_direction": m["expected"]} for m in METRICS],
            "experiment_rollout": {"enabled": True, "rollout_percentage": 100, "feature_state_value": {"type": "string", "value": urls[0]},
                                   "multivariate_feature_state_values": mv,
                                   "audience": {"match": "any", "segment_ids": [self.segment]}}})
        self.call("POST", f"environments/{self.env_key}/experiments/{exp['id']}/start/")
        self.feature, self.experiment = name, exp["id"]
        return {"flag": name, "experiment_id": exp["id"]}

    # ---------- one URL for everyone: the site asks Flagsmith which version to show ----------
    CHECKOUT = "agent_checkout"  # read by shop/app.js

    def _env_id(self) -> int:
        return next(e["id"] for e in _list(self.call("GET", f"environments/?project={self.project}")) if e["api_key"] == self.env_key)

    def _feature(self, name: str):
        return next((f for f in _list(self.call("GET", f"projects/{self.project}/features/?search={name}")) if f["name"] == name), None)

    def start_flag_experiment(self, tag: str, values: list[str], task: str, metrics: list[str] | None = None, name: str | None = None) -> dict:
        """Experiment on the shop's own flag. Humans keep the first value; agents are split."""
        f = self._feature(self.CHECKOUT) or self.call("POST", f"projects/{self.project}/features/", {
            "name": self.CHECKOUT, "type": "MULTIVARIATE", "initial_value": values[0], "default_enabled": True,
            "description": "Which checkout the shop shows. Humans get the default; agents get what Mr. Smith tests or ships.",
            "multivariate_options": [{"type": "unicode", "string_value": v, "default_percentage_allocation": 0} for v in values[1:]]})
        # Start clean: finish an old run (keeping the default) and remove an old agents-only override.
        for x in _list(self.call("GET", f"environments/{self.env_key}/experiments/")):
            if (x.get("feature", {}).get("id") if isinstance(x.get("feature"), dict) else x.get("feature")) == f["id"] and x["status"] == "running":
                self.call("POST", f"environments/{self.env_key}/experiments/{x['id']}/complete/", {"rollout_decision": "control"})
        self._clear_agent_override(f["id"])
        self.urls, self.feature = values, self.CHECKOUT
        opts = _list(self.call("GET", f"projects/{self.project}/features/{f['id']}/mv-options/"))
        mv = []
        for opt in opts:
            key = KEYS[values.index(opt["string_value"])]
            if opt.get("key") != key:  # nested create drops `key`; PUT the full object (Flagsmith bug we found)
                body = {k: v for k, v in opt.items() if k not in ("id", "uuid")}
                opt = self.call("PUT", f"projects/{self.project}/features/{f['id']}/mv-options/{opt['id']}/", {**body, "feature": f["id"], "key": key})
            mv.append({"multivariate_feature_option": opt["id"], "percentage_allocation": 100 // len(values)})
        exp = self.call("POST", f"environments/{self.env_key}/experiments/", {
            "feature": f["id"], "name": name or f"Mr. Smith {tag}",
            "hypothesis": f"Agents finish more often, with fewer tokens and steps, on the agent-ready checkout. Task: {task}"[:1000],
            # Flagsmith shows the metric with the lowest id as primary, so `metrics` picks which ones this experiment tracks.
            "metrics": [{"metric": self.metric_ids[m["key"]], "expected_direction": m["expected"]} for m in METRICS if not metrics or m["key"] in metrics],
            "experiment_rollout": {"enabled": True, "rollout_percentage": 100, "feature_state_value": {"type": "string", "value": values[0]},
                                   "multivariate_feature_state_values": mv, "audience": {"match": "any", "segment_ids": [self.segment]}}})
        self.call("POST", f"environments/{self.env_key}/experiments/{exp['id']}/start/")
        self.experiment, self.feature_id = exp["id"], f["id"]
        return {"flag": self.CHECKOUT, "experiment_id": exp["id"]}

    def _clear_agent_override(self, feature_id: int):
        env_id = self._env_id()
        for s in _list(self.call("GET", f"features/feature-segments/?environment={env_id}&feature={feature_id}")):
            if s.get("segment") == self.segment:
                self.call("DELETE", f"features/feature-segments/{s['id']}/")

    def value_for(self, actor: str) -> str:
        """What Flagsmith serves a new visitor of this kind (human or agent), right now."""
        r = self.http.post(self.api + "identities/", headers={"X-Environment-Key": self.env_key},
                           json={"identifier": f"probe_{actor}_{secrets.token_hex(3)}", "traits": [{"trait_key": "actor", "trait_value": actor}]})
        return next(x["feature_state_value"] for x in r.json()["flags"] if x["feature"]["name"] == self.feature)

    def ship_to_agents(self, value: str) -> dict:
        """End the experiment keeping the default for humans, then serve `value` to the ai_agents segment only."""
        self.call("POST", f"environments/{self.env_key}/experiments/{self.experiment}/complete/", {"rollout_decision": "control"})
        f = self._feature(self.feature)
        self._clear_agent_override(f["id"])
        env_id = self._env_id()
        fsg = self.call("POST", "features/feature-segments/", {"feature": f["id"], "segment": self.segment, "environment": env_id})
        self.call("POST", "features/featurestates/", {"feature": f["id"], "environment": env_id, "feature_segment": fsg["id"], "enabled": True,
                                                       "feature_state_value": {"type": "unicode", "string_value": value}})
        return {"agents": self.value_for("agent"), "humans": self.value_for("human")}

    # ---------- what an app would do ----------
    def site_for(self, uid: str) -> int:
        """Ask Flagsmith which site this agent gets: the index of its URL."""
        r = self.http.post(self.api + "identities/", headers={"X-Environment-Key": self.env_key},
                           json={"identifier": uid, "traits": [{"trait_key": "actor", "trait_value": "agent"}]})
        r.raise_for_status()
        flag = next(x for x in r.json()["flags"] if x["feature"]["name"] == self.feature)
        v = flag.get("feature_state_value")
        return self.urls.index(v) if v in self.urls else 0

    def assign(self, prefix: str, per_site: int) -> list[list[str]]:
        """Enrol agents until each site has `per_site` of them. Flagsmith picks the site for every agent."""
        arms: list[list[str]] = [[] for _ in self.urls]
        for _ in range(per_site * 30):
            if all(len(a) >= per_site for a in arms):
                break
            uid = f"{prefix}_{secrets.token_hex(3)}"
            arm = self.site_for(uid)
            if len(arms[arm]) < per_site:
                arms[arm].append(uid)
        return arms

    def send(self, events: list[dict]):
        now = int(time.time() * 1000)
        for e in events:
            e.setdefault("timestamp", now)
        self.http.post(self.api + "events/", headers={"X-Environment-Key": self.env_key}, json={"events": events})

    def exposure(self, uid: str, arm: int):
        self.send([{"event": "$flag_exposure", "feature_name": self.feature, "identifier": uid,
                    "value": KEYS[arm], "metadata": {"experiment_id": self.experiment, "source": "mr-smith"}}])

    def report(self, uid: str, finished: bool, steps: int, ms: int, tokens: int):
        ev = [{"event": "agent_steps", "identifier": uid, "value": steps},
              {"event": "time_to_purchase_ms", "identifier": uid, "value": ms}]
        if tokens:
            ev.append({"event": "agent_tokens", "identifier": uid, "value": tokens})
        if finished:
            ev.append({"event": "task_completed", "identifier": uid})
        self.send(ev)

    def results(self, wait: float = 20) -> dict | None:
        """Ask Flagsmith to recompute the experiment, then return its results."""
        path = f"environments/{self.env_key}/experiments/{self.experiment}/results/"
        try:
            self.call("POST", path + "refresh/")
        except RuntimeError:
            pass
        end = time.time() + wait
        res = None
        while time.time() < end:
            time.sleep(2)
            res = self.call("GET", path)
            res = res.get("results", res) if isinstance(res, dict) else res
            asof, asked = res.get("as_of"), res.get("refresh_requested_at")
            if asof and (not asked or asof >= asked):
                break
        return res
