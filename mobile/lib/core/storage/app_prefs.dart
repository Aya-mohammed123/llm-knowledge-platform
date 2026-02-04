import 'package:shared_preferences/shared_preferences.dart';

class AppPrefs {
  static const _kBaseUrl = 'base_url';

  Future<String?> getBaseUrl() async {
    final sp = await SharedPreferences.getInstance();
    return sp.getString(_kBaseUrl);
  }

  Future<void> setBaseUrl(String url) async {
    final sp = await SharedPreferences.getInstance();
    await sp.setString(_kBaseUrl, url);
  }
}
