"""Which packages to read: the most used ones, and everything found under words where long number tables are likely."""
import gzip, json, re, subprocess, sys, urllib.parse
from read import get

WORDS = """statistics math mathematics numerical probability distribution gamma erf special-functions integration quadrature gauss regression
matrix linear-algebra random color colorspace cie astronomy solar moon sun ephemeris geodesy geo projection wgs84 utm physics chemistry units
conversion finance black-scholes options interpolation fft dsp filter window wavelet audio resample science scientific bessel legendre simulation
ode runge-kutta optimization thermodynamics steam weather tide spectrum colorimetry noise biology bioinformatics calendar hijri kalman orbit
satellite sgp4 geomagnetic bmi growth blas numeric normal-distribution quantile bayes health medical clinical nutrition food electronics thermistor
battery radio antenna acoustics loudness ocean marine sailing aviation atmosphere climate hydrology soil evapotranspiration geology seismic
earthquake nuclear radiation isotope periodic-table element material steel structural engineering fluid pipe hvac psychrometric energy photovoltaic
photometry lighting camera lens optics image-processing neural-network machine-learning gps gnss navigation map elevation geoid""".split()

def npm():
    names = set()
    for w in WORDS:
        for start in (0, 250, 500):
            b = get(f"https://registry.npmjs.org/-/v1/search?size=250&from={start}&text={urllib.parse.quote(w)}")
            found = json.loads(b)["objects"] if b else []
            names.update(x["package"]["name"] for x in found)
            if len(found) < 250:
                break
    subprocess.run("npm pack npm-high-impact --silent && tar xzf npm-high-impact-*.tgz", shell=True, check=True)
    names.update(re.findall(r"^\s*'([\w@./-]+)',?$", open("package/lib/top.js").read(), re.M))
    return names

def pypi():
    return {r["project"] for r in json.loads(get("https://raw.githubusercontent.com/hugovk/top-pypi-packages/main/top-pypi-packages.min.json", 9**9))["rows"]}

def crates():
    names = set()
    for query in ("", *(f"&category={c}" for c in ("mathematics", "science", "algorithms", "simulation", "science::geo", "science::bioinformatics", "graphics", "multimedia", "aerospace", "finance"))):
        for page in range(1, 51 if not query else 11):
            b = get(f"https://crates.io/api/v1/crates?per_page=100&page={page}&sort=downloads{query}")
            found = json.loads(b)["crates"] if b else []
            names.update(x["id"] for x in found)
            if len(found) < 100:
                break
    return names

def cran():
    text = gzip.decompress(get("https://cloud.r-project.org/src/contrib/PACKAGES.gz", 9**9)).decode()
    return {f"{n}_{v}" for n, v in re.findall(r"^Package: (\S+)\nVersion: (\S+)", text, re.M)}

if __name__ == "__main__":
    for kind, f in (("npm", npm), ("pypi", pypi), ("crate", crates), ("cran", cran)):
        names = sorted(f())
        print(kind, len(names), file=sys.stderr)
        for n in names:
            print(kind, n, sep="\t")
