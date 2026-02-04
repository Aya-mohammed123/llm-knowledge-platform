import 'dart:io';
import 'package:dio/dio.dart';
import 'api_client.dart';

class ApiService {
  ApiService(String baseUrl) : _dio = ApiClient(baseUrl).dio {
    _dio.interceptors.add(
      LogInterceptor(requestBody: true, responseBody: false),
    );
  }

  final Dio _dio;

  Exception _mapDioError(DioException e) {
    final status = e.response?.statusCode;
    final data = e.response?.data;

    String message = 'Network error';
    if (data is Map && data['detail'] != null) {
      message = data['detail'].toString();
    } else if (e.message != null) {
      message = e.message!;
    }

    return Exception('[$status] $message');
  }

  Future<bool> health() async {
    try {
      final res = await _dio.get('/health');
      return res.statusCode == 200;
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<Map<String, dynamic>> uploadDocument({required File file}) async {
    try {
      final form = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          file.path,
          filename: file.uri.pathSegments.isNotEmpty
              ? file.uri.pathSegments.last
              : 'upload.pdf',
        ),
      });

      final res = await _dio.post(
        '/documents/upload',
        data: form,
        options: Options(contentType: 'multipart/form-data'),
      );

      return Map<String, dynamic>.from(res.data as Map);
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<Map<String, dynamic>> extract(String storedFilename) async {
    try {
      final res = await _dio.post('/documents/$storedFilename/extract');
      return Map<String, dynamic>.from(res.data as Map);
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<Map<String, dynamic>> chunk(
    String storedFilename, {
    int chunkSize = 800,
    int overlap = 150,
  }) async {
    try {
      final res = await _dio.post(
        '/documents/$storedFilename/chunk',
        queryParameters: {'chunk_size': chunkSize, 'overlap': overlap},
      );
      return Map<String, dynamic>.from(res.data as Map);
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<Map<String, dynamic>> index(
    String storedFilename, {
    int dim = 1024,
  }) async {
    try {
      final res = await _dio.post(
        '/documents/$storedFilename/index',
        queryParameters: {'dim': dim},
      );
      return Map<String, dynamic>.from(res.data as Map);
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<Map<String, dynamic>> bm25Index(String storedFilename) async {
    try {
      final res = await _dio.post('/documents/$storedFilename/bm25-index');
      return Map<String, dynamic>.from(res.data as Map);
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<Map<String, dynamic>> chat({
    required String storedFilename,
    required String query,
    int topK = 5,
    int dim = 1024,
    double alpha = 0.6,
    int faissK = 20,
    int bm25K = 20,
  }) async {
    try {
      final res = await _dio.post(
        '/chat',
        data: {
          "stored_filename": storedFilename,
          "query": query,
          "top_k": topK,
          "dim": dim,
          "alpha": alpha,
          "faiss_k": faissK,
          "bm25_k": bm25K,
        },
      );
      return Map<String, dynamic>.from(res.data as Map);
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<Map<String, dynamic>> agentChat({
    required String storedFilename,
    required String message,
    int maxSteps = 6,
    int dim = 1024,
    double alpha = 0.6,
  }) async {
    try {
      // ✅ baseUrl already includes /api/v1 (from ApiClient)
      final res = await _dio.post(
        '/agents/chat',
        data: {
          "stored_filename": storedFilename,
          "message": message,
          "max_steps": maxSteps,
          "dim": dim,
          "alpha": alpha,
        },
      );
      return Map<String, dynamic>.from(res.data as Map);
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }

  Future<String> metrics() async {
    try {
      // ✅ baseUrl already includes /api/v1
      final res = await _dio.get(
        '/metrics',
        options: Options(responseType: ResponseType.plain),
      );
      return res.data?.toString() ?? '';
    } on DioException catch (e) {
      throw _mapDioError(e);
    }
  }
}
