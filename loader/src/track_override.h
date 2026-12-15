#pragma once
#include <windows.h>
#include <cstring>
#include <string>

// Where the platform puts files this session. set_file writes to one folder: from platform 2.9.0, on Azimuth 1.0 or
// later without Extra Options, the Azimuth folder's own layer on the game's temp drive; otherwise
// <game>\mediaoverride. The platform doesn't say which, so the loader writes a fresh probe with set_file and looks.
namespace TrackOverride {
inline std::wstring LayerRoot(const std::wstring& azimuthDir) {
    return azimuthDir + L"\\data\\titles\\1A96545B\\tmp\\fh2-platform\\media";
}
inline bool Holds(const std::wstring& file, const std::string& text) {
    HANDLE handle = CreateFileW(file.c_str(), GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                                nullptr, OPEN_EXISTING, 0, nullptr);
    if (handle == INVALID_HANDLE_VALUE) return false;
    char buffer[64] = {};
    DWORD read = 0;
    const bool same = ReadFile(handle, buffer, sizeof buffer, &read, nullptr) && read == text.size() &&
        !memcmp(buffer, text.data(), read);
    CloseHandle(handle);
    return same;
}
// probe: the media path set_file has just written `nonce` to. azimuthDir is empty when no probe was written.
inline std::wstring Root(const std::wstring& azimuthDir, const std::wstring& gameDir, const std::wstring& probe,
                         const std::string& nonce) {
    if (!azimuthDir.empty() && Holds(LayerRoot(azimuthDir) + L"\\" + probe, nonce)) return LayerRoot(azimuthDir);
    return gameDir + L"\\mediaoverride";
}
// The database the game reads with the mods' rows. With the layer, the platform builds it there, except with FH2MP in
// the Azimuth folder, where it stays in mediaoverride. With Extra Options and car packs the game reads eo-media's
// first, but mediaoverride's gets the same mods' rows.
inline std::wstring Database(const std::wstring& root, const std::wstring& gameDir) {
    const std::wstring own = root + L"\\Stripped\\gamedbRC.slt";
    const DWORD attributes = GetFileAttributesW(own.c_str());
    if (attributes != INVALID_FILE_ATTRIBUTES && !(attributes & FILE_ATTRIBUTE_DIRECTORY)) return own;
    return gameDir + L"\\mediaoverride\\Stripped\\gamedbRC.slt";
}
}
