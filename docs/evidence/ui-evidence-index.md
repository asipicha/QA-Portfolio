# UI evidence index — 40 browser scenarios

The preserved [eight-image gallery](screenshots.md) is verified historical CI evidence. The expanded workflow generates the following 40 screenshot/trace pairs only after the actual test assertions pass. The new evidence gate checks every case ID against JUnit results, PNG dimensions, and trace ZIP integrity. Consult the live [workflow runs](https://github.com/asipicha/QA-Portfolio/actions/workflows/ci.yml) and select a successful run containing this expanded check before using the artifacts.

Download the `python-playwright` artifact and open `diagnostics/evidence-manifest.json`. Its screenshot and trace paths are relative to the diagnostics directory. Replay any trace using `python -m playwright show-trace <path-to-zip>`. Traces may contain disposable fixture credentials/session data; use them only for this isolated demo and do not republish sensitive real-world traces.

| Case | Scenario | Automated screenshot | Automated trace | Independent UI |
|---|---|---|---|---|
| UI01 | Valid login | screenshots/UI01.png | traces/UI01.zip | Not run |
| UI02 | Reject wrong password | screenshots/UI02.png | traces/UI02.zip | Not run |
| UI03 | Missing username | screenshots/UI03.png | traces/UI03.zip | Not run |
| UI04 | Missing password | screenshots/UI04.png | traces/UI04.zip | Not run |
| UI05 | Logout | screenshots/UI05.png | traces/UI05.zip | Not run |
| UI06 | Session survives refresh | screenshots/UI06.png | traces/UI06.zip | Not run |
| UI07 | Revoked session after refresh | screenshots/UI07.png | traces/UI07.zip | Not run |
| UI08 | Name ascending | screenshots/UI08.png | traces/UI08.zip | Not run |
| UI09 | Name descending | screenshots/UI09.png | traces/UI09.zip | Not run |
| UI10 | Price ascending | screenshots/UI10.png | traces/UI10.zip | Not run |
| UI11 | Price descending | screenshots/UI11.png | traces/UI11.zip | Not run |
| UI12 | Search match | screenshots/UI12.png | traces/UI12.zip | Not run |
| UI13 | No search match | screenshots/UI13.png | traces/UI13.zip | Not run |
| UI14 | Case-insensitive search | screenshots/UI14.png | traces/UI14.zip | Not run |
| UI15 | Empty cart | screenshots/UI15.png | traces/UI15.zip | Not run |
| UI16 | Add a product | screenshots/UI16.png | traces/UI16.zip | Not run |
| UI17 | Repeated add | screenshots/UI17.png | traces/UI17.zip | Not run |
| UI18 | Multiple products | screenshots/UI18.png | traces/UI18.zip | Not run |
| UI19 | Update quantity | screenshots/UI19.png | traces/UI19.zip | Not run |
| UI20 | Reject invalid quantity | screenshots/UI20.png | traces/UI20.zip | Not run |
| UI21 | Remove product | screenshots/UI21.png | traces/UI21.zip | Not run |
| UI22 | Cart persistence | screenshots/UI22.png | traces/UI22.zip | Not run |
| UI23 | Successful checkout | screenshots/UI23.png | traces/UI23.zip | Not run |
| UI24 | Missing customer | screenshots/UI24.png | traces/UI24.zip | Not run |
| UI25 | Invalid postal code | screenshots/UI25.png | traces/UI25.zip | Not run |
| UI26 | Cancel checkout | screenshots/UI26.png | traces/UI26.zip | Not run |
| UI27 | Order history | screenshots/UI27.png | traces/UI27.zip | Not run |
| UI28 | Empty order history | screenshots/UI28.png | traces/UI28.zip | Not run |
| UI29 | Empty task board | screenshots/UI29.png | traces/UI29.zip | Not run |
| UI30 | Create task with priority | screenshots/UI30.png | traces/UI30.zip | Not run |
| UI31 | Whitespace-only task | screenshots/UI31.png | traces/UI31.zip | Not run |
| UI32 | Trim task title | screenshots/UI32.png | traces/UI32.zip | Not run |
| UI33 | Complete task | screenshots/UI33.png | traces/UI33.zip | Not run |
| UI34 | Reopen task | screenshots/UI34.png | traces/UI34.zip | Not run |
| UI35 | Filter open tasks | screenshots/UI35.png | traces/UI35.zip | Not run |
| UI36 | Filter completed tasks | screenshots/UI36.png | traces/UI36.zip | Not run |
| UI37 | Edit task | screenshots/UI37.png | traces/UI37.zip | Not run |
| UI38 | Cancel edit | screenshots/UI38.png | traces/UI38.zip | Not run |
| UI39 | Delete target only | screenshots/UI39.png | traces/UI39.zip | Not run |
| UI40 | Task persistence | screenshots/UI40.png | traces/UI40.zip | Not run |

For independent browser testing, use the [manual capture plan](../manual-ui-evidence.csv) and [execution guide](../manual-execution.md). A screenshot or trace produced by automation is not a manual execution record.
