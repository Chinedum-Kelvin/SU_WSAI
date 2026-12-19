"""Command line: python -m wsai <command>.

  run     the Whole Self (mind + body); writes out/whole_self_report.md
  train   train the SID encoder on the corpus; writes out/encoder.pt, out/training_report.md,
          out/suggested_links.tsv
  ask     ask a question; answers only with stored SIDs and their sources
  realm   the three-central system learning a staged task (PyTorch)
  bench   linear vs network centres on a task that is not a straight line
  lab     the pre-registered stage-skipping experiment; writes out/lab_results.md
  data    the data chain: keygen, init, crawl, collect, prepare, approve, sign, register,
          verify, status (training data enters only through registered blocks)
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path


def _read(p: str) -> str:
    return Path(p).read_text(encoding="utf-8")


def cmd_run(a) -> None:
    from .mind import OwnerAction
    from .whole_self import WholeSelf, write_report

    w = WholeSelf.boot(_read(a.seed), a.config, a.energy)
    if a.owner and Path(a.owner).exists():
        w.pending_owner = OwnerAction.parse_all(_read(a.owner))
    if a.learned_links:
        from .learn import encoder as enc

        if not Path(a.encoder).exists():
            sys.exit(f"{a.encoder} not found: run `python -m wsai train` first")
        w.mind.link_suggester = enc.suggester(enc.load(a.encoder))
    print("step  regime                    mind-mu  cross  energy  coher  resid  body-mu  condensed")
    steps = []
    for _ in range(a.steps):
        s = w.step()
        steps.append(s)
        o = s.observation
        print(f"{s.tick:>4}  {str(s.report.regime):<24} {s.report.mu.value:>7.2f}  {len(s.report.crossings):>5}  "
              f"{o.energy:>6.2f}  {o.coherence:>5.2f}  {o.residue:>5.2f}  {s.mu_cell:>7.2f}  {s.condensed}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(write_report(w, steps, a.seed, a.config), encoding="utf-8")
    print(f"report written to {a.out}")


def cmd_train(a) -> None:
    from .learn import encoder as enc
    from .mind import parse_corpus

    sids = parse_corpus(_read(a.seed))
    n_corpus = len(sids)
    sids += _chain_sids(a.chain)
    links = enc.owner_links_from(_read(a.owner)) if a.owner and Path(a.owner).exists() else []
    cfg = enc.EncoderConfig(epochs=a.epochs, seed=a.rng)
    t0 = time.time()
    res = enc.train(sids, links, cfg, log=print)
    Path("out").mkdir(exist_ok=True)
    enc.save(res.model, cfg, a.encoder)
    known = enc.relations(sids, links)
    floor = enc.relation_floor(res.model, sids, known)
    sug = enc.suggest(res.model, sids, known, top=a.suggest, floor=floor)
    closest = enc.suggest(res.model, sids, known, top=5, floor=-1.0)
    terms = {s.id: s.term for s in sids}
    lines = ["# Suggested relations from the trained encoder.", "# Suggestions only. To accept one, copy its",
             "# link line into data/owner_actions.tsv and remove the leading '# '.", ""]
    for x, y, sc in sug:
        lines += [f"# {sc:.2f}  {terms[x]}  ~  {terms[y]}", f"# link\t{x}\t{y}"]
    Path(a.suggestions).write_text("\n".join(lines) + "\n", encoding="utf-8")
    rep = ["# SID encoder: training report", "",
           f"Corpus {a.seed}: {n_corpus} SIDs; data chain {a.chain or '(not used)'}: {res.n_sids - n_corpus} "
           f"registered records. {res.n_relations} relations found in the corpus "
           f"(shared source page, one names the other, or linked by the owner). {cfg.epochs} epochs, "
           f"seed {cfg.seed}, {time.time() - t0:.1f} s on CPU.", "",
           f"Loss: first epoch {res.losses[0]:.3f}, last epoch {res.losses[-1]:.3f}.", "",
           "## Held-out relations (20% of relations hidden during training)", "",
           "| Ranker | MRR | Recall@5 | Queries |", "| --- | --- | --- | --- |"]
    for k, v in res.heldout.items():
        rep.append(f"| {k} | {v['mrr']:.3f} | {v['recall@5']:.3f} | {v['queries']} |")
    rep += ["", "MRR: 1 means the hidden partner was ranked first every time. Read the trained row against "
            "TF-IDF: if it is not higher, the encoder is not yet earning its place on this corpus, and "
            "`ask` still works from TF-IDF alone.", "",
            f"## Suggested relations ({len(sug)})", "",
            f"A pair is suggested only if the model puts it at least as close as the weakest relation your "
            f"corpus already holds (similarity {floor:.2f}).", ""]
    rep += [f"- {sc:.2f}: {terms[x]} ({x}) ~ {terms[y]} ({y})" for x, y, sc in sug] or [
        "- None. No pair your notes leave unrelated comes that close."]
    rep += ["", "Closest unrelated pairs, for interest only (not suggested unless listed above):", ""]
    rep += [f"- {sc:.2f}: {terms[x]} ~ {terms[y]}" for x, y, sc in closest]
    Path(a.report).write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep[8:8 + len(res.heldout) + 2]))
    print(f"model {a.encoder}; report {a.report}; suggestions {a.suggestions}")


def _chain_sids(chain_dir):
    """Registered records only, from a chain that verifies end to end."""
    if not chain_dir:
        return []
    from .data.chain import Chain, to_sids

    return to_sids(Chain(chain_dir).records())


def cmd_ask(a) -> None:
    from datetime import datetime, timezone

    from .ask import Index, answer
    from .explore import log_unanswered
    from .mind import parse_corpus

    idx = Index(parse_corpus(_read(a.seed)) + _chain_sids(a.chain), a.encoder)
    q = " ".join(a.question)
    print(answer(idx, q, a.k))
    if not idx.search(q, a.k):
        # what it could not answer becomes something to go out and learn (`explore`)
        log_unanswered(a.unanswered, q, datetime.now(timezone.utc).isoformat(timespec="seconds"))


def cmd_explore(a) -> None:
    from .explore import already_fetched, find_gaps, go, read_unanswered, write_requests
    from .mind import parse_corpus

    a.chain = a.chain or "chain"  # explore always keeps to the data chain (default folder: chain)
    sids = parse_corpus(_read(a.seed)) + _chain_sids(a.chain if (Path(a.chain) / "blocks").exists() else None)
    reqs = find_gaps(sids, read_unanswered(a.unanswered), already_fetched(a.chain), a.max, lang=a.lang)
    write_requests(a.out, reqs)
    web = [r for r in reqs if r.url]
    print(f"{len(web)} things to go out and learn, {len(reqs) - len(web)} only you can answer -> {a.out}")
    for r in reqs:
        print(f"  {r.rank:>2}. [{r.kind}] {r.term}: {r.reason}" + (f"  {r.url}" if r.url else ""))
    if a.go:
        rep = go(reqs, a.chain, delay=a.delay)
        print(f"went out: {rep['fetched']} fetched, {rep['kept']} kept; batch {rep['batch']} is at '{rep['stage']}'.")
        if rep["stage"] == "approved":
            print(f"It waits for your signature: python -m wsai data sign {rep['batch']}, then data register "
                  f"{rep['batch']}, then train --chain {a.chain}.")


def cmd_realm(a) -> None:
    from .learn.centrals import Config, Realm

    r = Realm(Config(hidden=a.hidden, task=a.task, batch=a.batch), a.rng)
    win = []
    for e in range(1, a.episodes + 1):
        rep = r.episode(True)
        win.append(abs(rep.error))
        if e % 100 == 0:
            o = r.restructure_from_audit()
            if o is not None:
                print(f"episode {e}: restructuring {o}")
        if e % max(1, a.episodes // 10) == 0:
            print(f"episode {e:>6}  mean |error| {sum(win) / len(win):.4f}  cohesion {rep.cohesion:.3f}  "
                  f"energy given {rep.supply.primary + rep.supply.secondary:.2f} of {r.cfg.energy_budget:.0f}")
            win.clear()


def cmd_bench(a) -> None:
    from .learn.centrals import Config, Realm

    print(f"Task: 12 chained steps, each y = a*x + b + 0.3*sin(3x). {a.episodes} episodes, batch {a.batch}, "
          f"seeds {a.seeds}, learning rate {a.lr} for both. Error: mean absolute error of the final output.")
    for name, hidden in (("linear centres (as in Rust)", 0), ("network centres (PyTorch)", 16)):
        errs = []
        for seed in range(1, a.seeds + 1):
            r = Realm(Config(hidden=hidden, task="nonlinear", batch=a.batch, learning_rate=a.lr), seed)
            for _ in range(a.episodes):
                r.episode(True)
            errs.append(sum(r.episode(True).mae for _ in range(100)) / 100)
        print(f"{name:<30} final mean |error| {sum(errs) / len(errs):.4f}  (per seed: "
              + ", ".join(f"{e:.4f}" for e in errs) + ")")


def cmd_lab(a) -> None:
    from .learn.lab import report

    t0 = time.time()
    md = report(range(1, a.seeds + 1))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(md, encoding="utf-8")
    print(md)
    print(f"({time.time() - t0:.1f} s) written to {a.out}")


def cmd_data(a) -> None:
    from .data import chain as ch

    c = ch.Chain(a.chain)
    if a.action == "keygen":
        try:
            priv, pub = ch.keygen(a.name, a.keys)
        except FileExistsError as e:
            raise SystemExit(f"not made: {e}")
        print(f"private key {priv} (keep it secret; never commit or share it)\npublic key  {pub}")
    elif a.action == "init":
        signers = {}
        for spec in a.signer:
            name, path = spec.split("=", 1)
            signers[name] = Path(path).read_text(encoding="utf-8").strip()
        signers.setdefault("owner", ch.public_hex(ch.load_key(a.key)))
        policy = ch.Policy(signers, ["owner"], max(a.quorum, 1))
        blk = c.init(policy, {"owner": ch.load_key(a.key)})
        print(f"genesis block {blk['block_hash'][:16]}… signers: {', '.join(sorted(signers))}; quorum {policy.quorum}")
    elif a.action == "crawl":
        from .data.crawler import Crawler, page_records

        urls, allow, depth = list(a.url), list(a.allow), a.depth
        if a.requests:  # the requests `explore` wrote: one page each, in its own named domain
            from .explore import read_requests

            reqs = [r for r in read_requests(a.requests) if r.url]
            urls += [r.url for r in reqs]
            allow += sorted({r.allow for r in reqs})
            depth = 0
        cr = Crawler(allow_domains=allow or None, max_pages=max(a.max_pages, len(urls)) if a.requests else a.max_pages,
                     max_depth=depth, delay=a.delay)
        pages = cr.crawl(urls)
        bid = c.search(page_records(pages), "web", f"crawl of {', '.join(urls[:5])}{' …' if len(urls) > 5 else ''}")
        lg = cr.log
        print(f"searched: batch {bid}: {lg.kept} pages kept of {lg.fetched} fetched; "
              f"{len(lg.refused_by_robots)} refused by robots.txt; {len(lg.noindex)} noindex; {len(lg.errors)} errors")
    elif a.action == "collect":
        files = []
        for f in a.files:  # v0.8: a folder means every .txt file in it (Windows does not expand *.txt)
            files += sorted(str(x) for x in Path(f).glob("*.txt")) if Path(f).is_dir() else [f]
        bid = c.search(ch.collect_files(files, a.tier, a.ref), "files", f"{len(files)} files, tier {a.tier}")
        print(f"searched: batch {bid}")
    elif a.action == "prepare":
        r = c.audit(a.batch)
        print(f"audited:   {len(r['kept'])} pages kept, {len(r['rejected'])} rejected")
        for pid, why in r["rejected"].items():
            print(f"  rejected {pid[:12]}: {'; '.join(why)}")
        for pid, fl in r["flags"].items():
            print(f"  flag     {pid[:12]}: {'; '.join(fl)}")
        print(f"compiled:  {c.compile(a.batch)} records")
        print(f"processed: Merkle root {c.process(a.batch)[:16]}…, {len(c.load(a.batch)['records'])} records")
    elif a.action == "approve":
        d = c.approve(a.batch)
        for k, v in d["votes"].items():
            print(f"  {k:<13} {v['vote']:<8} {v['why']}")
        print(("approved" if d["passed"] else "ceased (kept in ceased/ for you to read)") +
              f": {d['yes']} yes, {d['no']} no, {d['abstain']} abstain")
    elif a.action == "sign":
        done = c.sign(a.batch, a.name, ch.load_key(a.key))
        print(f"signed by {a.name}; " + ("ready to register" if done else "more signatures needed"))
    elif a.action == "register":
        b = c.register(a.batch)
        print(f"registered block {b['header']['height']} ({b['block_hash'][:16]}…) with {b['header']['records']} records")
    elif a.action == "improve":
        from .su.improve import write

        path = write(su, door, a.out if hasattr(a, "out") and a.out else "out")
        print(path.read_text(encoding="utf-8"))
    elif a.action == "verify":
        print(f"chain verifies: height {c.verify()}, every link, record and signature checked")
    elif a.action == "status":
        blocks = c.blocks()
        print(f"{len(blocks)} blocks, {sum(len(b['records']) for b in blocks)} registered records")
        for b in c.pending():
            print(f"pending {b['batch_id']}: at '{b['stages'][-1]['stage']}' ({b['stages'][-1]['note']})")


def cmd_life(a) -> None:
    from .life import Conditions, LifeConfig, Simulation
    from .life.measure import summary

    if a.action == "experiment":
        from .life.experiment import run, run_returning

        if a.returning:  # v0.8: the re-run with seasons that return (docs/prereg_emergence_v0.8.md)
            results, table = run_returning(a.out, workers=a.workers)
            print(table)
            print(f"\nwritten: {a.out}/returning_results.md and {a.out}/returning_runs.csv")
            return
        results, table = run(a.out, workers=a.workers)
        print(table)
        print(f"\nwritten: {a.out}/emergence_results.md and {a.out}/emergence_runs.csv")
        return
    sim = Simulation(LifeConfig(conditions=Conditions.named(a.condition)), a.world_seed)
    step = max(1, a.ticks // 10)
    for t in range(1, a.ticks + 1):
        sim.step()
        if t % step == 0:
            L = sim.log
            print(f"tick {t:>6}  alive {L['pop'][-1]:>4}  births {sum(L['births']):>5}  deaths {sum(L['deaths']):>5}  "
                  f"season {'good' if L['b_good'][-1] else 'bad '}  condensed {sum(L['condensed']):>5}  "
                  f"set aside {sum(L['set_aside']):>5}  world condensations {sim.world_condensations}")
    for e in sim.events:
        if e["event"] != "world condensed":
            print(f"tick {e['tick']:>6}  {e['event']}" + ("" if e.get("built", True) else "  (not built yet: nothing enters)"))
    for k, v in summary(sim, min(a.ticks // 4, 1000)).items():
        print(f"{k:<22} {v:.4g}")


def cmd_su_freeze(a, state: Path, su, door, wait: float = 15.0) -> None:
    """Decision 18 (b): `su freeze --reason "..." --sign keys/owner.key` freezes the SU; `su freeze --off --sign
    keys/owner.key` thaws it. Signed by you and recorded with its reason, like sleep: no being is told anything.
    While `su serve` runs, the request is left beside the save and the running SU takes it within a second."""
    import json as _json
    from datetime import datetime, timezone

    from .data import chain as ch
    from .su import govern
    from .su.server import FREEZE_ANSWER, FREEZE_REQUEST, SERVING, save_world

    if not a.sign:
        raise SystemExit("a freeze or thaw is signed by you: add --sign keys/owner.key")
    if not a.off and not (a.reason or "").strip():
        raise SystemExit('a freeze is recorded with its reason: add --reason "..."')
    patch = {"kind": "freeze", "on": not a.off, "reason": (a.reason or "").strip(), "source": "the owner (su freeze)",
             "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    patch = govern.sign_patch(patch, ch.load_key(a.sign))
    if getattr(a, "saved", False):  # you know no server is running: apply it to the save, and clear what a stopped
        (state / SERVING).unlink(missing_ok=True)  # server left behind
        (state / FREEZE_REQUEST).unlink(missing_ok=True)
    elif (state / SERVING).exists():  # the SU is being served: hand the signed request to it
        answer = state / FREEZE_ANSWER
        answer.unlink(missing_ok=True)
        (state / FREEZE_REQUEST).write_text(_json.dumps(patch), encoding="utf-8")
        t0 = time.time()
        while time.time() - t0 < wait and not answer.exists():
            time.sleep(0.2)
        if answer.exists():
            got = _json.loads(answer.read_text(encoding="utf-8"))
            answer.unlink(missing_ok=True)
            if not got.get("ok"):
                raise SystemExit(f"not applied: {got.get('why')}")
            e = got["entry"]
            print("unchanged: it was already so" if e.get("unchanged") else
                  f"the running SU is {'frozen' if e['on'] else 'thawed'}; it is recorded in its chain")
            return
        # (review of pull request 10) never fall back to the save while a server may still be live: it would keep
        # running unfrozen and later write over the save. The request stays; a live server takes it when it catches up,
        # and a stopped one takes it at the start of the next `su serve`.
        raise SystemExit(f"no running SU answered within {wait:.0f} seconds. The signed request is left in {state}: "
                         "a running `su serve` takes it as soon as it can, and the next `su serve` takes it at once. "
                         f"If you are sure no server is running (the {SERVING} file was left by one that stopped), "
                         "run the same command again with --saved to apply it to the saved SU now.")
    try:
        e = su.freeze(patch)
    except govern.Refused as err:
        save_world(state, su, door)  # the refusal is on the record too
        raise SystemExit(f"not applied: {err}")
    save_world(state, su, door)
    print("unchanged: it was already so" if e.get("unchanged") else
          f"the SU is {'frozen: nothing moves inside until you thaw it' if e['on'] else 'thawed: it moves on again'}; "
          "it is recorded in its chain")


def cmd_su(a) -> None:
    """The SU: start it once, then serve it as a game, run it headless, update it, or check it."""
    import json as _json
    import signal

    from .su.cosmos import SU
    from .su.door import Door
    from .su.server import Engine, load_world, save_world, serve
    from .su.word import ApiBible

    if a.action == "key":
        return cmd_su_key(a)
    state = Path(a.state)
    exists = (state / "world.pkl").exists()
    if a.action == "start":
        if exists:
            raise SystemExit(f"the SU already exists in {state}; it is started only once. Use `su serve` or `su update`.")
        owner_pub = Path("keys") / "owner.pub"
        if not owner_pub.exists():  # v0.9.1, decision 17 (b): every ground or natural-law change carries your signature
            raise SystemExit("no owner key in keys/owner.pub. Make one first with `python -m wsai data keygen` "
                             "(keep keys/owner.key secret and backed up), then start again.")
        word = None if a.offline else ApiBible.from_env()
        if word is None and not a.offline:
            raise SystemExit("no API.Bible key yet. Run `python -m wsai su key set`, then `python -m wsai su key test`, "
                             "then start again. (Or pass --offline to found it on the verse references only, marked unread; "
                             "you can read the Word into it later with `su update --read-word`.)")
        from .su.records import Signer

        su = SU.start(word, signer=Signer.load_or_create(state / "steward.key"),
                      owner_public=owner_pub.read_text(encoding="utf-8").strip() if owner_pub.exists() else None)
        save_world(state, su, Door(su))
        read = all(w["read"] for w in su.founding)
        print(f"SU started: {len(su.planes)} planes, {len(su.universes)} universes, founded on {len(su.founding)} verses "
              f"({'text read' if read else 'references only, unread'}). Saved in {state}.")
        print(f"Every record is signed with the steward key in {state / 'steward.key'} (keep it beside the save). "
              + ("Ground and natural-law updates need your signature (keys/owner.key)." if su.owner_public else
                 "No owner key was found in keys/owner.pub, so ground and natural-law updates are not signed: "
                 "run `python -m wsai data keygen` before `su start` to require your signature."))
        return
    if not exists:
        raise SystemExit(f"no SU in {state}: run `python -m wsai su start` first")
    su, door = load_world(state)
    from .su.records import Signer

    su.attach_signer(Signer.load_or_create(state / "steward.key"))  # v0.8: every new record entry is signed
    if a.action == "serve":
        from .su.server import SERVING

        eng = Engine(su, door, state, tps=a.tps, word=ApiBible.from_env())
        httpd = serve(eng, a.host, a.port)
        (state / SERVING).write_text(str(os.getpid()), encoding="utf-8")  # so `su freeze` reaches the running SU
        eng.start()
        print(f"SU is running. Open http://{a.host}:{a.port}  (Ctrl+C sleeps it; it wakes where it was)")
        if su.frozen:
            print(f"It is frozen by you ({su.frozen['reason']}): nothing moves inside until "
                  "`python -m wsai su freeze --off --sign keys/owner.key`.")
        def _stop(*_):
            raise KeyboardInterrupt
        signal.signal(signal.SIGTERM, _stop)
        try:
            httpd.serve_forever(poll_interval=0.3)
        except KeyboardInterrupt:
            pass
        finally:
            eng.stop.set()
            if eng.thread:
                eng.thread.join(timeout=5)
            eng.save()
            httpd.server_close()
            (state / SERVING).unlink(missing_ok=True)
            print("SU is asleep. Saved.")
    elif a.action == "freeze":  # decision 18 (b): an emergency freeze, signed by you and recorded with its reason
        cmd_su_freeze(a, state, su, door)
    elif a.action == "run":
        if su.frozen:
            print(f"the SU is frozen by you ({su.frozen['reason']}); nothing moves until you thaw it "
                  "(`python -m wsai su freeze --off --sign keys/owner.key`)")
        for r in range(a.rounds):
            su.round(a.base_ticks)
        save_world(state, su, door)
        print(_json.dumps(su.atlas(), indent=1, default=str))
    elif a.action == "status":
        at = su.atlas()
        print(f"SU v{at['version']} · founded on the Word ({'text read' if at['word_read'] else 'references only'}) · "
              f"{at['crossings']} crossings · {at['left_the_su']} left the SU · {at['updates']} updates")
        for p in at["planes"]:
            print(f"\n{p['title']}  ({p['meaning']})")
            for u in p["universes"]:
                print(f"  {u['title']:<12} tick {u['tick']:>7}  level {u['level']:>3}  rises to {u['ceiling_name']:<10} "
                      f"living {u['population']:>4} (natives {u['natives']}, from elsewhere {u['foreigners']})  "
                      f"gates {', '.join(u['gates']) or '-'}  founded on {u['founding']}")
        print(f"\ndoor open for humans: {door.status()['open']}")
        if at.get("frozen"):
            print(f"FROZEN by the owner since {at['frozen'].get('at') or '?'}: {at['frozen']['reason']}")
    elif a.action == "update":
        if a.read_word:
            word = ApiBible.from_env()
            if word is None:
                raise SystemExit("no API.Bible key: run `python -m wsai su key set` first")
            entry = su.read_word(word)
            save_world(state, su, door)
            print(f"the Word is read: {entry['read']} founding verses now stand on their text "
                  "(universes opened from now on are formed from it; those already open keep the seeds they were born with)")
            return
        if not a.patch:
            raise SystemExit("give --patch FILE (a JSON update) or --read-word")
        from .su import govern

        patch = _json.loads(Path(a.patch).read_text(encoding="utf-8-sig"))
        patch.setdefault("source", "the owner (su update)")
        if a.sign:
            from .data import chain as ch

            patch = govern.sign_patch(patch, ch.load_key(a.sign))
        try:
            entry = su.update(patch)
        except govern.Refused as e:
            save_world(state, su, door)  # the refusal is on the record too
            raise SystemExit(f"not applied: {e}")
        save_world(state, su, door)
        if entry.get("council"):
            c = entry["council"]
            print(f"the realm council passed it: {c['yes']} yes, {c['no']} no, {c['abstain']} abstained")
        print("updated:", {k: v for k, v in entry.items() if k != "council"})
    elif a.action == "owner":  # v0.9.1 (decision 17): does the SU know your key; give it once, or replace it signed
        from .su import govern

        if a.what != "set":
            print(f"owner key: {su.owner_public}" if su.owner_public else
                  "this SU has no owner key yet: run `python -m wsai su owner set` to give it keys/owner.pub")
            return
        new_pub = Path(a.public or "keys/owner.pub")
        if not new_pub.exists():
            raise SystemExit(f"no public key at {new_pub}: make one with `python -m wsai data keygen`")
        patch = {"kind": "owner_key", "public": new_pub.read_text(encoding="utf-8").strip()}
        if su.owner_public and a.sign:
            from .data import chain as ch

            patch = govern.sign_patch(patch, ch.load_key(a.sign))
        try:
            entry = su.set_owner(patch)
        except govern.Refused as e:
            save_world(state, su, door)  # the refusal is on the record too
            raise SystemExit(f"not applied: {e}. Sign with the key it replaces: --sign path/to/old.key")
        save_world(state, su, door)
        print("unchanged: the SU already knows this key" if entry.get("unchanged") else
              f"the SU now knows your key ({entry['by']}); every ground or natural-law change needs your signature")
    elif a.action == "switch":  # v0.9.1 (G3): a signed update that switches a way of working on or off
        from .su import govern

        key = govern.SWITCHES.get(a.what or "")
        if key is None:
            raise SystemExit(f"say what to switch: {' | '.join(govern.SWITCHES)} (add --off to switch it off)")
        patch = {"kind": "switch", "set": {key: not a.off}, "source": "the owner (su switch)"}
        if a.sign:
            from .data import chain as ch

            patch = govern.sign_patch(patch, ch.load_key(a.sign))
        elif su.owner_public:
            raise SystemExit("this SU needs your signature for a switch: add --sign keys/owner.key")
        try:
            entry = su.update(patch)
        except govern.Refused as e:
            save_world(state, su, door)  # the refusal is on the record too
            raise SystemExit(f"not applied: {e}")
        save_world(state, su, door)
        print(f"switched {a.what} {'off' if a.off else 'on'} ({entry['by']}); it is recorded in the SU's chain")
    elif a.action == "improve":
        from .su.improve import write

        path = write(su, door, a.out if hasattr(a, "out") and a.out else "out")
        print(path.read_text(encoding="utf-8"))
    elif a.action == "laws":
        from .su import laws

        for uid, rep_ in laws.check_all(su).items():
            u = su.universes[uid]
            print(f"\n{u.title} ({su.planes[u.plane].title})")
            for name, r in rep_.items():
                print(f"  {'ok ' if r['ok'] else 'BROKEN'} {name:<28} {r['detail']}")
            for name, r in laws.tri_axial(u.sim).items():
                print(f"  {'ok ' if r['ok'] else 'not yet'} {name:<28} {r['detail']}")
    elif a.action == "health":
        from .su import health

        rep_all = health.all_realms(su)
        save_world(state, su, door)
        for uid, rep_ in rep_all.items():
            u = su.universes[uid]
            bad = [n for n, r in rep_.items() if not r["ok"]]
            print(f"\n{u.title} ({su.planes[u.plane].title}): {'healthy' if not bad else 'needs care: ' + ', '.join(bad)}")
            for name, r in rep_.items():
                print(f"  {'ok ' if r['ok'] else 'FAIL'} {name:<40} {r['detail']}")
    elif a.action == "measure":
        from .su import measures

        for u in su.universes.values():
            e = measures.emergence(u.sim)
            print(f"{u.title:<12} living {e['living']:>4}  emergence tests passed {e['passed']}/5  "
                  + ", ".join(k for k, v in e["tests"].items() if v))
    elif a.action == "habitability":  # v0.9 (E1)
        from .su import habitability

        for uid, r in habitability.all_realms(su).items():
            u = su.universes[uid]
            flag = "" if r["feeds_its_people"] in (True, None) else "  STARVES ITS PEOPLE"
            print(f"{u.title:<12} H {r['H']}  living {r['living']}  deaths {r['deaths']} "
                  f"(hunger share {r['hunger_share']}, mean age {r['mean_age_at_death']})  "
                  f"upkeep {r['mean_upkeep']}  bite {r['mean_bite']}{flag}")
    elif a.action == "physics":  # v0.9 (N3, N2, N1)
        from .su import physics

        r = physics.report(su)
        print(f"universes {r['universes']}, seeded by a mother {r['seeded']}; laws born {r['laws_born']} "
              f"(in {r['daughters_with_new_laws']} daughters), manifest {r['laws_manifest']} "
              f"(descent of laws {'on' if r['law_descent'] else 'off'})")
        for b in r["born"]:
            print(f"  {b['universe']} (from {b['mother']}), Condition 11 {'kept' if b['condition_11'] else 'broken'}:")
            votes = b["council"] if "yes" not in b["council"] else {k: b["council"] for k in b["laws"]}  # v0.9 records
            manifest = b["manifest"] if not isinstance(b["manifest"], bool) else (list(b["laws"]) if b["manifest"] else [])
            for k, v in b["laws"].items():
                c = votes[k]
                print(f"    {k} = {v}: council {c['yes']} yes {c['no']} no; "
                      f"{'manifest' if k in manifest else 'not taken up'}")
    elif a.action == "gravity":  # v0.9 (G1, S3); v0.9.1: the four-force tick, and a listing per being
        from .life import forces
        from .su import gravity

        for uid, r in gravity.all_realms(su).items():
            u = su.universes[uid]
            print(f"{u.title:<12} {r}  four-force tick: {forces.report(u.sim)}")
            if a.what == "beings":
                for row in gravity.beings(u.sim):
                    print("   ", row)
    elif a.action == "abstract":  # v0.11 (G5): beings who abstract, tested by Condition 11 (N19)
        from .su import abstraction

        for uid, u in su.universes.items():
            print(f"{u.title:<12} {abstraction.report(u.sim)}")
            if a.what == "beings":
                for row in abstraction.find(u.sim):
                    print("   ", row)
    elif a.action == "realm":  # v0.11 (#5): the Orders and Parts, measured, never steered
        from .su import realm

        for uid, u in su.universes.items():
            print(f"{u.title:<12} {realm.report(u.sim)}")
            if a.what == "beings":
                for slot, piece in realm.pieces(u.sim).items():
                    print("   ", int(u.sim.uid[slot]), piece)
    elif a.action == "unity":  # v0.11 (#1, C16): each centre's share of the realm council's vote, per plane
        from .su import unity

        print("the Unity is", "on" if getattr(su, "unity", False) else "off (twelve equal votes)")
        for plane in su.planes:
            print(f"{plane:<12} {unity.report([u.sim for u in su._plane_universes(plane)])['weights']}")
    elif a.action == "domains":  # v0.11 (#2, decision 7): the seven ways, rungs as weights
        from .su import domains

        print("domain-making is", "on" if getattr(su, "domain_making", False) else "off")
        for uid, u in su.universes.items():
            print(f"{u.title:<12} {domains.report(u)}")
    elif a.action == "dimensions":  # v0.11 (#3, B11): space by plane, time by his weighted rule
        from .su import dimensions

        for uid, u in su.universes.items():
            print(f"{u.title:<12} {dimensions.report(u, su.planes[u.plane])}")
    elif a.action == "nested":  # v0.11 (#4, B12, F27): inner universes and the Reboot Camp
        from .su import nested

        print("nested realms are", "on" if getattr(su, "nested_realms", False) else "off")
        for row in nested.report(su):
            print("   ", row)
    elif a.action == "niches":  # v0.11 (#7, E4): kinds alive, fit, and ended universes
        from .su import niches

        for uid, u in su.universes.items():
            tag = " (ended)" if getattr(u, "ended", False) else ""
            print(f"{u.title:<12}{tag} {niches.report(u.sim)}")
    elif a.action == "graph":  # v0.10 (B10): beings as nodes, bonds as edges
        from .su import measures

        for uid, u in su.universes.items():
            print(f"{u.title:<12} {measures.graph(u.sim)}")
    elif a.action == "verify":
        n = su.verify()
        e = su.check_energy()
        print(f"{n} record entries verified: every link and signature holds, and the universes' chains agree with "
              f"what they witnessed of one another ({su.unsigned()} entries were written before a steward key was attached). "
              f"Energy across universes balances "
              f"(exported {e['exported']:.3f} = imported {e['imported']:.3f} + returned to earth {e['outflow']:.3f})")


def cmd_su_key(a) -> None:
    """Add, test or find the API.Bible key. v0.8: one command does it all.

    `python -m wsai su key` asks for the key, shows what you pasted (so a double paste is plain to see),
    saves it in keys/bible.key and tests it straight away. `--hidden` hides what you paste.
    There is also a page for it in the game (http://127.0.0.1:8740/key) and, on Windows, the file
    `Set Bible Key.bat` to double-click."""
    import getpass

    from .su.word import BIBLE_ID_FILE, ApiBible, clean_key, diagnose, find_key, pasted_twice, save_key

    what = a.what or "set"
    if what == "set":
        if a.value:
            raw = a.value
        elif getattr(a, "hidden", False):
            raw = getpass.getpass("Paste your API.Bible key once and press Enter (it will not show): ")
        else:
            raw = input("Paste your API.Bible key once and press Enter: ")
        k = clean_key(raw)
        if pasted_twice(raw):
            print(f"You pasted the key more than once; it is kept once ({len(k)} characters).")
        where = save_key(raw)
        if a.bible_id:
            BIBLE_ID_FILE.write_text(a.bible_id.strip() + "\n", encoding="utf-8")
        print(f"Saved: {k[:4]}…{k[-2:]} ({len(k)} characters) in {where.resolve()}. This folder is never committed.")
        if getattr(a, "offline", False):
            return
        what = "test"  # test it at once: one command, start to finish
    if what == "where":
        key, src = find_key()
        print(f"key found in {src}: {key[:4]}…{key[-2:]} ({len(key)} characters)" if key else src)
        return
    if what == "test":
        key, src = find_key()
        if not key:
            raise SystemExit(src)
        print(f"Testing the key from {src} ({key[:4]}…{key[-2:]}, {len(key)} characters) against rest.api.bible …")
        rep = diagnose(ApiBible.from_env())
        if rep["ok"]:
            if not BIBLE_ID_FILE.exists():
                BIBLE_ID_FILE.parent.mkdir(parents=True, exist_ok=True)
                BIBLE_ID_FILE.write_text(rep["nasb1995"] + "\n", encoding="utf-8")
            print(f"OK. {rep['bibles']} Bibles readable; NASB 1995 id {rep['nasb1995']}; "
                  f"read {rep['sample']['ref']} ({rep['sample']['chars']} letters). {rep['sample']['copyright']}")
            print("You can now run: python -m wsai su start   (or, if your SU already exists: su update --read-word)")
        else:
            print(f"Not working: {rep['problem']}\nFix: {rep['fix']}")
            raise SystemExit(1)
        return
    raise SystemExit("use: su key   (or: su key set | su key test | su key where)")


def main(argv=None) -> None:
    # Windows consoles default to an old code page; the SU prints names and marks it cannot show.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(prog="wsai", description="Whole Self AI and the Simulated Universe (SU_WSAI v0.8)")
    sub = p.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--seed", default="data/seed.tsv", help="corpus file")
    common.add_argument("--encoder", default="out/encoder.pt")
    common.add_argument("--chain", default=None, help="data chain directory: also use its registered records")

    r = sub.add_parser("run", parents=[common], help="run the Whole Self")
    r.add_argument("--steps", type=int, default=16)
    r.add_argument("--config", default="config/condensation.toml")
    r.add_argument("--energy", type=int, default=80)
    r.add_argument("--owner", default="data/owner_actions.tsv")
    r.add_argument("--learned-links", action="store_true", help="let the trained encoder suggest relations")
    r.add_argument("--out", default="out/whole_self_report.md")
    r.set_defaults(f=cmd_run)

    t = sub.add_parser("train", parents=[common], help="train the SID encoder")
    t.add_argument("--owner", default="data/owner_actions.tsv")
    t.add_argument("--epochs", type=int, default=300)
    t.add_argument("--rng", type=int, default=2026_11_18)
    t.add_argument("--suggest", type=int, default=10)
    t.add_argument("--report", default="out/training_report.md")
    t.add_argument("--suggestions", default="out/suggested_links.tsv")
    t.set_defaults(f=cmd_train)

    q = sub.add_parser("ask", parents=[common], help="ask; answers only from stored SIDs")
    q.add_argument("question", nargs="+")
    q.add_argument("-k", type=int, default=5)
    q.add_argument("--unanswered", default="out/unanswered.tsv", help="where unanswered questions are logged for `explore`")
    q.set_defaults(f=cmd_ask)

    m = sub.add_parser("realm", help="the three-central system learning a staged task")
    m.add_argument("--episodes", type=int, default=2000)
    m.add_argument("--rng", type=int, default=7)
    m.add_argument("--hidden", type=int, default=0, help="0 = linear centres; e.g. 16 = network centres")
    m.add_argument("--task", choices=["linear", "nonlinear"], default="linear")
    m.add_argument("--batch", type=int, default=1)
    m.set_defaults(f=cmd_realm)

    b = sub.add_parser("bench", help="linear vs network centres on a curved task")
    b.add_argument("--episodes", type=int, default=1500)
    b.add_argument("--batch", type=int, default=8)
    b.add_argument("--seeds", type=int, default=3)
    b.add_argument("--lr", type=float, default=0.2)
    b.set_defaults(f=cmd_bench)

    l = sub.add_parser("lab", help="the stage-skipping experiment")
    l.add_argument("--seeds", type=int, default=100)
    l.add_argument("--out", default="out/lab_results.md")
    l.set_defaults(f=cmd_lab)

    d = sub.add_parser("data", help="the data chain")
    d.add_argument("action", choices=["keygen", "init", "crawl", "collect", "prepare", "approve", "sign",
                                      "register", "verify", "status"])
    d.add_argument("batch", nargs="?", help="batch id (prepare, approve, sign, register)")
    d.add_argument("--chain", default="chain")
    d.add_argument("--keys", default="keys", help="keygen: where to write keys")
    d.add_argument("--name", default="owner", help="keygen/sign: signer name")
    d.add_argument("--key", default="keys/owner.key", help="init/sign: private key file")
    d.add_argument("--signer", action="append", default=[], help="init: name=path/to/name.pub (repeatable)")
    d.add_argument("--quorum", type=int, default=1)
    d.add_argument("--url", action="append", default=[], help="crawl: start URL (repeatable)")
    d.add_argument("--allow", action="append", default=[], help="crawl: stay within this domain (repeatable)")
    d.add_argument("--requests", default=None, help="crawl: the learning requests file `explore` wrote")
    d.add_argument("--max-pages", type=int, default=50)
    d.add_argument("--depth", type=int, default=2)
    d.add_argument("--delay", type=float, default=1.0, help="crawl: seconds between requests to one host")
    d.add_argument("--files", nargs="*", default=[], help="collect: your own text files")
    d.add_argument("--tier", type=int, default=1, help="collect: 1 your words, 2 arrangements, 3 graded, 4 AI text")
    d.add_argument("--ref", default=None, help="collect: source reference, e.g. P150")
    d.set_defaults(f=cmd_data)

    e = sub.add_parser("explore", parents=[common], help="find what it does not know, and go out to learn it")
    e.add_argument("--unanswered", default="out/unanswered.tsv")
    e.add_argument("--out", default="out/learning_requests.tsv")
    e.add_argument("--max", type=int, default=20, help="most web requests per round")
    e.add_argument("--lang", default="en", help="Wikipedia language")
    e.add_argument("--go", action="store_true", help="fetch them and take the batch up to approval (stops before signing)")
    e.add_argument("--delay", type=float, default=1.0)
    e.set_defaults(f=cmd_explore)

    lf = sub.add_parser("life", help="the emergence world: self-learning lifeforms")
    lf.add_argument("action", choices=["run", "experiment"])
    lf.add_argument("--condition", default="refine", choices=["refine", "continuous", "evolution_only", "random"])
    lf.add_argument("--ticks", type=int, default=4000)
    lf.add_argument("--world-seed", type=int, default=1)
    lf.add_argument("--workers", type=int, default=None)
    lf.add_argument("--returning", action="store_true", help="experiment: the v0.8 re-run with seasons that return")
    lf.add_argument("--out", default="out")
    lf.set_defaults(f=cmd_life)

    su = sub.add_parser("su", help="the Simulated Universe: start once, then serve it as a game")
    su.add_argument("action", choices=["start", "serve", "run", "status", "update", "verify", "improve", "key",
                                       "laws", "health", "measure", "habitability", "physics", "gravity", "graph", "abstract", "realm", "unity", "domains", "dimensions", "nested", "niches", "switch", "owner",
                                       "freeze"])
    su.add_argument("--reason", help="freeze: why (recorded with it; needed to freeze)")
    su.add_argument("--saved", action="store_true", help="freeze: apply to the saved SU (no server is running)")
    su.add_argument("--public", help="owner set: the new public key (default keys/owner.pub)")
    su.add_argument("--off", action="store_true", help="switch: switch it off instead of on; freeze: thaw it")
    su.add_argument("--sign", help="update: sign with your private key (keys/owner.key) for ground or natural laws")
    su.add_argument("what", nargs="?", help="key: set (the default) | test | where; gravity: beings; "
                                            "switch: seeding | feeding | four-force; owner: set")
    su.add_argument("--hidden", action="store_true", help="key set: hide what you paste")
    su.add_argument("--value", help="key set: the key itself (otherwise you are asked, and it is not shown)")
    su.add_argument("--bible-id", help="key set: pin the API.Bible id of the NASB 1995")
    su.add_argument("--read-word", action="store_true", help="update: read the founding verses' text now")
    su.add_argument("--out", default="out", help="improve: where the report and proposals go")
    su.add_argument("--state", default="su_state", help="where the SU sleeps between runs")
    su.add_argument("--offline", action="store_true", help="start: found it on verse references only")
    su.add_argument("--host", default="127.0.0.1")
    su.add_argument("--port", type=int, default=8740)
    su.add_argument("--tps", type=float, default=4.0, help="serve: ticks a second where a player is inside")
    su.add_argument("--rounds", type=int, default=10)
    su.add_argument("--base-ticks", type=int, default=50)
    su.add_argument("--patch", help="update: a JSON file describing the update")
    su.set_defaults(f=cmd_su)

    a = p.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
