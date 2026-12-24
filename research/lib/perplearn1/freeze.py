# ruff: noqa
import hashlib, json, time

f = [
    "code/extend.py",
    "code/features.py",
    "code/tradfi.py",
    "code/ev.py",
    "code/robust_once.py",
    "code/simcheck.py",
    "../wt-crypto/src/grimstrade/perp_gym.py",
]
json.dump(
    dict(
        frozen=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
        policy="three-signal mix, once a day, 12 hours after the 00:00 UTC close",
        files={x: hashlib.sha256(open(x, "rb").read()).hexdigest() for x in f},
    ),
    open("frozen.json", "w"),
    indent=1,
)
print(open("frozen.json").read())
