#include "track_override.h"
#include <cassert>
#include <cstdio>
#include <string>

static void Write(const std::wstring& path, const std::string& text) {
    for (size_t slash = path.find(L'\\', 3); slash != std::wstring::npos; slash = path.find(L'\\', slash + 1))
        CreateDirectoryW(path.substr(0, slash).c_str(), nullptr);
    HANDLE file = CreateFileW(path.c_str(), GENERIC_WRITE, 0, nullptr, CREATE_ALWAYS, 0, nullptr);
    assert(file != INVALID_HANDLE_VALUE);
    DWORD written = 0;
    assert(WriteFile(file, text.data(), static_cast<DWORD>(text.size()), &written, nullptr) && written == text.size());
    CloseHandle(file);
}
static void Remove(const std::wstring& path) {
    DeleteFileW(path.c_str());
}

int main() {
    wchar_t temp[MAX_PATH] = {};
    assert(GetTempPathW(MAX_PATH, temp));
    const std::wstring root = std::wstring(temp) + L"trackloader-override-" + std::to_wstring(GetCurrentProcessId());
    const std::wstring azimuth = root + L"\\Azimuth", game = root + L"\\Mount";
    const std::wstring layer = TrackOverride::LayerRoot(azimuth), override = game + L"\\mediaoverride";
    const std::wstring probe = L"TrackLoader\\override-probe.txt";
    const std::wstring layerDb = layer + L"\\Stripped\\gamedbRC.slt", overrideDb = override + L"\\Stripped\\gamedbRC.slt";

    // No probe written: mediaoverride, as before.
    assert(TrackOverride::Root(L"", game, probe, "1") == override);
    assert(TrackOverride::Database(override, game) == overrideDb);

    // Azimuth 1.0 without Extra Options: set_file wrote to the layer, and the platform built the database there.
    Write(layer + L"\\" + probe, "2");
    Write(layerDb, "db");
    assert(TrackOverride::Root(azimuth, game, probe, "2") == layer);
    assert(TrackOverride::Database(layer, game) == layerDb);

    // FH2MP in the Azimuth folder: files go to the layer, the database stays in mediaoverride.
    Remove(layerDb);
    assert(TrackOverride::Database(layer, game) == overrideDb);

    // A layer left from an earlier session: an old probe and database there don't count when this session's probe
    // isn't there.
    Write(layerDb, "old");
    Write(override + L"\\" + probe, "3");
    assert(TrackOverride::Root(azimuth, game, probe, "3") == override);
    assert(TrackOverride::Database(override, game) == overrideDb);

    Remove(layer + L"\\" + probe);
    Remove(layerDb);
    Remove(override + L"\\" + probe);
    puts("Override folder tests passed: layer, FH2MP's mediaoverride database, stale layer, no probe.");
}
