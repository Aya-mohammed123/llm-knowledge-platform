class DocumentContext {
  final String originalFilename;
  final String storedFilename;

  bool extracted = false;
  bool chunked = false;
  bool indexed = false;
  bool bm25Indexed = false;

  DocumentContext({
    required this.originalFilename,
    required this.storedFilename,
  });
}
