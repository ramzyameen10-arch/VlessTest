#!/usr/bin/env python3
"""Apply Ittisali branding to a freshly checked-out official v2rayNG source tree.

Only branding and the main Compose screen are changed. The VPN engine, services,
configuration importers, transport code, and connection actions remain upstream.
"""
from __future__ import annotations
import re
import shutil
import sys
from pathlib import Path

PACKAGE_ID = "com.ramzyameen.ittisali"
APP_LABEL = "اتصالي"

EXTRA_IMPORTS = [
    "import androidx.compose.foundation.layout.Arrangement",
    "import androidx.compose.foundation.layout.Box",
    "import androidx.compose.foundation.layout.Row",
    "import androidx.compose.foundation.layout.Spacer",
    "import androidx.compose.foundation.layout.fillMaxWidth",
    "import androidx.compose.foundation.layout.height",
    "import androidx.compose.foundation.shape.RoundedCornerShape",
    "import androidx.compose.material.icons.Icons",
    "import androidx.compose.material.icons.filled.ArrowDropDown",
    "import androidx.compose.material3.Button",
    "import androidx.compose.material3.ButtonDefaults",
    "import androidx.compose.material3.Card",
    "import androidx.compose.material3.CardDefaults",
    "import androidx.compose.material3.DropdownMenu",
    "import androidx.compose.material3.DropdownMenuItem",
    "import androidx.compose.material3.Icon",
    "import androidx.compose.material3.MaterialTheme",
    "import androidx.compose.material3.OutlinedButton",
    "import androidx.compose.material3.Text",
    "import androidx.compose.runtime.mutableStateOf",
    "import androidx.compose.runtime.getValue",
    "import androidx.compose.runtime.setValue",
    "import androidx.compose.ui.Alignment",
    "import androidx.compose.ui.text.font.FontWeight",
    "import androidx.compose.ui.unit.dp",
    "com.v2ray.ang.handler.MmkvManager",
]

HOME_BLOCK = '''IttisaliHomeContent(
                modifier = Modifier.fillMaxSize().padding(innerPadding),
                selectedGuid = selectedGuid,
                refreshToken = groups.hashCode().toString() + isLoading.toString(),
                displayText = displayText,
                isRunning = isRunning,
                onSelectServer = { guid -> onAction(MainAction.SelectServer(guid)) }
            )'''

HELPER = r'''

@Composable
private fun IttisaliHomeContent(
    modifier: Modifier = Modifier,
    selectedGuid: String?,
    refreshToken: String,
    displayText: String,
    isRunning: Boolean,
    onSelectServer: (String) -> Unit,
) {
    var profiles by remember(refreshToken) { mutableStateOf(loadIttisaliProfiles()) }
    var expanded by remember { mutableStateOf(false) }
    val selectedName = profiles.firstOrNull { it.first == selectedGuid }?.second
        ?: profiles.firstOrNull()?.second
        ?: "لا توجد تكوينات بعد"

    Column(
        modifier = modifier.padding(horizontal = 22.dp, vertical = 24.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(18.dp),
    ) {
        Spacer(modifier = Modifier.height(8.dp))
        Text(
            text = "اتصالي",
            style = MaterialTheme.typography.headlineLarge,
            fontWeight = FontWeight.Bold,
            color = MaterialTheme.colorScheme.primary,
        )
        Text(
            text = "اتصالك بالإنترنت بخطوة واحدة",
            style = MaterialTheme.typography.bodyLarge,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )

        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(
                containerColor = MaterialTheme.colorScheme.surfaceVariant,
            ),
        ) {
            Column(
                modifier = Modifier.fillMaxWidth().padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Text(
                    text = "اختر التكوين",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.SemiBold,
                )
                Box(modifier = Modifier.fillMaxWidth()) {
                    OutlinedButton(
                        onClick = { expanded = true },
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(14.dp),
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = androidx.compose.foundation.layout.Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(text = selectedName, maxLines = 1)
                            Icon(
                                imageVector = Icons.Filled.ArrowDropDown,
                                contentDescription = "اختيار التكوين",
                            )
                        }
                    }
                    DropdownMenu(
                        expanded = expanded,
                        onDismissRequest = { expanded = false },
                        modifier = Modifier.fillMaxWidth(),
                    ) {
                        if (profiles.isEmpty()) {
                            DropdownMenuItem(
                                text = { Text("استورد تكويناً من القائمة أولاً") },
                                onClick = { expanded = false },
                            )
                        } else {
                            profiles.forEach { (guid, name) ->
                                DropdownMenuItem(
                                    text = { Text(name, maxLines = 1) },
                                    onClick = {
                                        onSelectServer(guid)
                                        expanded = false
                                    },
                                )
                            }
                        }
                    }
                }
                Text(
                    text = "تظهر أسماء التكوينات فقط، ولا تُعرض بيانات الخادم هنا.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }

        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(22.dp),
            colors = CardDefaults.cardColors(
                containerColor = MaterialTheme.colorScheme.surface,
            ),
        ) {
            Column(
                modifier = Modifier.fillMaxWidth().padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Text(
                    text = if (isRunning) "متصل" else "غير متصل",
                    style = MaterialTheme.typography.titleLarge,
                    fontWeight = FontWeight.Bold,
                    color = if (isRunning) MaterialTheme.colorScheme.primary
                        else MaterialTheme.colorScheme.onSurface,
                )
                Text(
                    text = displayText,
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                Text(
                    text = "استخدم زر الاتصال الأصلي أسفل الشاشة للاتصال أو الفصل.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
    }
}

private fun loadIttisaliProfiles(): List<Pair<String, String>> {
    return MmkvManager.decodeAllServerList().mapNotNull { guid ->
        val profile = MmkvManager.decodeServerConfig(guid) ?: return@mapNotNull null
        val displayName = profile.remarks.trim().ifEmpty { "تكوين" }
        guid to displayName
    }
}
'''


def replace_main_screen(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    marker = "if (groups.isNotEmpty()) {"
    if "IttisaliHomeContent(" in text:
        return  # idempotent
    start = text.find(marker)
    if start < 0:
        raise RuntimeError(f"Could not find expected main-screen insertion point: {marker}")
    open_brace = text.find("{", start)
    end = find_matching_brace(text, open_brace)
    text = text[:start] + HOME_BLOCK + text[end + 1:]

    # Add only imports that are not already present. Keep source package namespace unchanged.
    lines = text.splitlines()
    package_index = next((i for i, line in enumerate(lines) if line.startswith("package ")), None)
    if package_index is None:
        raise RuntimeError("MainScreen.kt has no package declaration")
    existing = set(line.strip() for line in lines if line.startswith("import "))
    additions = [line for line in EXTRA_IMPORTS if line not in existing]
    lines[package_index + 1:package_index + 1] = [""] + additions
    text = "\n".join(lines) + "\n"
    text = text.rstrip() + HELPER + "\n"
    path.write_text(text, encoding="utf-8")


def find_matching_brace(text: str, open_pos: int) -> int:
    """Find matching Kotlin brace while ignoring comments and quoted strings."""
    depth = 0
    i = open_pos
    state = "normal"
    block_depth = 0
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        nxt2 = text[i + 2] if i + 2 < len(text) else ""
        if state == "normal":
            if ch == "/" and nxt == "/":
                state = "line_comment"; i += 2; continue
            if ch == "/" and nxt == "*":
                state = "block_comment"; block_depth = 1; i += 2; continue
            if ch == '"' and nxt == '"' and nxt2 == '"':
                state = "raw_string"; i += 3; continue
            if ch == '"':
                state = "string"; i += 1; continue
            if ch == "'":
                state = "char"; i += 1; continue
            if ch == "{": depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return i
        elif state == "line_comment":
            if ch == "\n": state = "normal"
        elif state == "block_comment":
            if ch == "/" and nxt == "*": block_depth += 1; i += 2; continue
            if ch == "*" and nxt == "/":
                block_depth -= 1; i += 2
                if block_depth == 0: state = "normal"
                continue
        elif state == "string":
            if ch == "\\": i += 2; continue
            if ch == '"': state = "normal"
        elif state == "raw_string":
            if ch == '"' and nxt == '"' and nxt2 == '"':
                state = "normal"; i += 3; continue
        elif state == "char":
            if ch == "\\": i += 2; continue
            if ch == "'": state = "normal"
        i += 1
    raise RuntimeError("Could not find matching closing brace in MainScreen.kt")


def set_app_label(res_dir: Path) -> int:
    changed = 0
    pattern = re.compile(r'(<string\b[^>]*\bname=["\']app_name["\'][^>]*>).*?(</string>)', re.DOTALL)
    for xml in res_dir.glob("values*/strings.xml"):
        raw = xml.read_text(encoding="utf-8")
        new, n = pattern.subn(lambda m: m.group(1) + APP_LABEL + m.group(2), raw)
        if n:
            xml.write_text(new, encoding="utf-8")
            changed += n
    if not changed:
        raise RuntimeError("No app_name string found in values*/strings.xml")
    return changed


def set_application_id(app_gradle: Path) -> None:
    raw = app_gradle.read_text(encoding="utf-8")
    pattern = re.compile(r'(\bapplicationId\s*=\s*)["\'][^"\']+["\']')
    new, n = pattern.subn(r'\1"' + PACKAGE_ID + '"', raw, count=1)
    if n != 1:
        if PACKAGE_ID in raw:
            new = raw
        else:
            raise RuntimeError("Could not find a single applicationId declaration in app/build.gradle.kts")
    # The F-Droid flavor adds an extra .fdroid suffix by default; remove it so the
    # resulting package ID is exactly the requested private application ID.
    new = re.sub(r'(?m)^(\s*)applicationIdSuffix\s*=\s*["\']\.fdroid["\']\s*$', r'\1applicationIdSuffix = ""', new)
    # Make the generated APK filename reflect the branded app as well.
    new = new.replace('"v2rayNG_${versionName}', '"Ittisali_${versionName}')
    app_gradle.write_text(new, encoding="utf-8")


def install_icon(app_res: Path, assets_dir: Path) -> None:
    # Legacy launcher resources: create density-specific PNGs.
    for density in ("ldpi", "mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
        source_dir = assets_dir / density
        target_dir = app_res / f"mipmap-{density}"
        if not source_dir.exists():
            raise RuntimeError(f"Missing icon source directory: {source_dir}")
        target_dir.mkdir(parents=True, exist_ok=True)
        for name in ("ic_launcher.png", "ic_launcher_round.png"):
            shutil.copy2(source_dir / name, target_dir / name)

    # Adaptive icon layers for Android 8.0+.
    (app_res / "drawable").mkdir(parents=True, exist_ok=True)
    (app_res / "values").mkdir(parents=True, exist_ok=True)
    (app_res / "mipmap-anydpi-v26").mkdir(parents=True, exist_ok=True)
    foreground = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFFFF"
        android:strokeWidth="4.5" android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M54,13 L86,25 L83,57 C80,75 68,88 54,96 C40,88 28,75 25,57 L22,25 Z" />
    <path android:fillColor="#00000000" android:strokeColor="#00E5D4"
        android:strokeWidth="4.8" android:strokeLineCap="round"
        android:pathData="M35,55 C43,44 58,39 72,43 M36,55 C48,53 61,59 72,70" />
    <path android:fillColor="#FFFFFFFF" android:pathData="M35,50 A5,5 0,1 0,35,60 A5,5 0,1 0,35,50" />
    <path android:fillColor="#FFFFFFFF" android:pathData="M72,38 A5,5 0,1 0,72,48 A5,5 0,1 0,72,38" />
    <path android:fillColor="#FFFFFFFF" android:pathData="M72,65 A5,5 0,1 0,72,75 A5,5 0,1 0,72,65" />
</vector>
'''
    (app_res / "drawable" / "ittisali_launcher_foreground.xml").write_text(foreground, encoding="utf-8")
    colors = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ittisali_launcher_background">#061A3F</color>
</resources>
'''
    (app_res / "values" / "ittisali_launcher_colors.xml").write_text(colors, encoding="utf-8")
    adaptive = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ittisali_launcher_background" />
    <foreground android:drawable="@drawable/ittisali_launcher_foreground" />
</adaptive-icon>
'''
    (app_res / "mipmap-anydpi-v26" / "ic_launcher.xml").write_text(adaptive, encoding="utf-8")
    (app_res / "mipmap-anydpi-v26" / "ic_launcher_round.xml").write_text(adaptive, encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: apply_branding.py <path-to-upstream-V2rayNG>", file=sys.stderr)
        raise SystemExit(2)
    root = Path(sys.argv[1]).resolve()
    app = root / "app"
    if not app.is_dir():
        raise SystemExit(f"Android app folder not found: {app}")
    res_dir = app / "src" / "main" / "res"
    gradle = app / "build.gradle.kts"
    main_screen = app / "src" / "main" / "java" / "com" / "v2ray" / "ang" / "ui" / "main" / "MainScreen.kt"
    assets = Path(__file__).resolve().parent / "assets"
    for required in (res_dir, gradle, main_screen, assets):
        if not required.exists():
            raise SystemExit(f"Required upstream path missing: {required}")
    count = set_app_label(res_dir)
    set_application_id(gradle)
    install_icon(res_dir, assets)
    replace_main_screen(main_screen)
    print(f"Ittisali branding applied: app label updated in {count} locale resources; package={PACKAGE_ID}")
    print("Changed only: app label, application ID, launcher icon and Compose main-screen content.")
    print("VPN core, services, profile importers and transport implementation were not modified.")

if __name__ == "__main__":
    main()
