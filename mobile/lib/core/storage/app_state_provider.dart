import 'package:flutter/foundation.dart';
import '../config/app_config.dart';
import '../network/api_service.dart';
import 'app_prefs.dart';

class AppStateProvider extends ChangeNotifier {
  final AppPrefs _prefs;

  AppStateProvider(this._prefs);

  bool ready = false;

  String baseUrl = AppConfig.defaultBaseUrl;
  String _storedFilename = '';

  String get storedFilename => _storedFilename;

  void setStoredFilename(String value) {
    _storedFilename = value;
    notifyListeners();
  }

  Future<void> init() async {
    baseUrl = await _prefs.getBaseUrl() ?? AppConfig.defaultBaseUrl;
    ready = true;
    notifyListeners();
  }

  Future<bool> testConnection(String url) async {
    final api = ApiService(url);
    try {
      return await api.health();
    } catch (_) {
      return false;
    }
  }

  Future<void> saveBaseUrl(String url) async {
    baseUrl = url;
    await _prefs.setBaseUrl(url);
    notifyListeners();
  }
}
