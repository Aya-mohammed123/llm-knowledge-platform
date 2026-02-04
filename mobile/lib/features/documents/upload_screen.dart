import 'dart:io';

import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/network/api_service.dart';
import '../../core/storage/app_state_provider.dart';
import '../../shared/widgets/app_scaffold.dart';
import '../../shared/widgets/brand_app_bar.dart';
import '../../shared/widgets/section_card.dart';
import '../../shared/widgets/status_banner.dart';
import '../../theme/app_assets.dart';
import '../../theme/app_colors.dart';
import 'document_context.dart';
import 'document_pipeline_screen.dart';

class UploadScreen extends StatefulWidget {
  const UploadScreen({super.key});

  @override
  State<UploadScreen> createState() => _UploadScreenState();
}

class _UploadScreenState extends State<UploadScreen> {
  bool _loading = false;
  File? _pickedFile;
  Map<String, dynamic>? _uploadResult;
  String? _error;

  Future<void> _pickFile() async {
    final res = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: const ['pdf', 'txt', 'md'],
      withData: false,
    );

    if (res == null || res.files.isEmpty) return;

    final path = res.files.single.path;
    if (path == null) {
      if (!mounted) return;
      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('Could not read file path')));
      return;
    }

    setState(() {
      _pickedFile = File(path);
      _uploadResult = null;
      _error = null;
    });
  }

  Future<void> _upload() async {
    if (_pickedFile == null) return;

    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final baseUrl = context.read<AppStateProvider>().baseUrl;
      final api = ApiService(baseUrl);

      final result = await api.uploadDocument(file: _pickedFile!);

      if (!mounted) return;
      setState(() => _uploadResult = result);

      ScaffoldMessenger.of(
        context,
      ).showSnackBar(const SnackBar(content: Text('Uploaded ✅')));

      final ctx = DocumentContext(
        originalFilename: result['original_filename']?.toString() ?? '',
        storedFilename: result['stored_filename']?.toString() ?? '',
      );

      context.read<AppStateProvider>().setStoredFilename(ctx.storedFilename);

      await Navigator.push(
        context,
        MaterialPageRoute(builder: (_) => DocumentPipelineScreen(doc: ctx)),
      );
    } catch (e) {
      if (!mounted) return;
      setState(() => _error = 'Upload error: $e');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final pickedName = _pickedFile?.path.split(Platform.pathSeparator).last;

    return AppScaffold(
      appBar: const BrandAppBar(
        title: 'Upload Document',
        subtitle: 'PDF / TXT / MD',
      ),
      body: Column(
        children: [
          SectionCard(
            child: Row(
              children: [
                ClipRRect(
                  borderRadius: BorderRadius.circular(14),
                  child: Container(
                    color: AppColors.surface,
                    padding: const EdgeInsets.all(10),
                    child: Image.asset(AppAssets.logo, width: 44, height: 44),
                  ),
                ),
                const SizedBox(width: 12),
                const Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'RAG Austria',
                        style: TextStyle(fontWeight: FontWeight.w900),
                      ),
                      SizedBox(height: 4),
                      Text(
                        'Upload a document and build the pipeline.',
                        style: TextStyle(color: AppColors.text2, fontSize: 12),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

          const SizedBox(height: 12),

          if (_error != null) ...[
            StatusBanner.error(_error!),
            const SizedBox(height: 12),
          ],

          SectionCard(
            child: Column(
              children: [
                OutlinedButton.icon(
                  onPressed: _loading ? null : _pickFile,
                  icon: const Icon(Icons.attach_file),
                  label: const Text('Pick File'),
                ),
                const SizedBox(height: 12),
                if (pickedName != null)
                  ListTile(
                    contentPadding: EdgeInsets.zero,
                    leading: const Icon(
                      Icons.description,
                      color: AppColors.accent,
                    ),
                    title: Text(pickedName),
                    subtitle: Text(
                      _pickedFile!.path,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(color: AppColors.text2),
                    ),
                  ),
                const SizedBox(height: 12),
                SizedBox(
                  width: double.infinity,
                  child: ElevatedButton.icon(
                    onPressed: (_pickedFile == null || _loading)
                        ? null
                        : _upload,
                    icon: _loading
                        ? const SizedBox(
                            width: 16,
                            height: 16,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : const Icon(Icons.cloud_upload),
                    label: Text(_loading ? 'Uploading...' : 'Upload'),
                  ),
                ),
              ],
            ),
          ),

          const SizedBox(height: 12),

          if (_uploadResult != null) ...[
            const Align(
              alignment: Alignment.centerLeft,
              child: Text(
                'Server Response',
                style: TextStyle(fontWeight: FontWeight.w900),
              ),
            ),
            const SizedBox(height: 8),
            SectionCard(
              child: Column(
                children: [
                  _kv('message', '${_uploadResult!['message']}'),
                  _kv(
                    'original_filename',
                    '${_uploadResult!['original_filename']}',
                  ),
                  _kv(
                    'stored_filename',
                    '${_uploadResult!['stored_filename']}',
                  ),
                  _kv('size_bytes', '${_uploadResult!['size_bytes']}'),
                ],
              ),
            ),
          ],
        ],
      ),
    );
  }

  Widget _kv(String k, String v) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 140,
            child: Text(
              k,
              style: const TextStyle(
                fontWeight: FontWeight.w700,
                color: AppColors.text2,
              ),
            ),
          ),
          Expanded(child: Text(v)),
        ],
      ),
    );
  }
}
