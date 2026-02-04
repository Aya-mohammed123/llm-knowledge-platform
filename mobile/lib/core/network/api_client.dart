import 'package:dio/dio.dart';
import '../config/app_config.dart';

class ApiClient {
  ApiClient(String baseUrl)
    : dio = Dio(
        BaseOptions(
          baseUrl: _normalizeBaseUrl(baseUrl) + AppConfig.apiPrefix,
          connectTimeout: const Duration(seconds: 10),
          receiveTimeout: const Duration(seconds: 90),
          sendTimeout: const Duration(seconds: 90),
          headers: const {'accept': 'application/json'},
        ),
      );

  final Dio dio;

  static String _normalizeBaseUrl(String url) {
    final u = url.trim();
    if (u.endsWith('/')) return u.substring(0, u.length - 1);
    return u;
  }
}
