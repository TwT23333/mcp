from call_error_extractor import call_error_extractor

if __name__ == "__main__":
    error_extractor_result = call_error_extractor(version="new", project_name="greplin-lucene-utils")
    print(error_extractor_result["errorCount"])
    print(error_extractor_result)