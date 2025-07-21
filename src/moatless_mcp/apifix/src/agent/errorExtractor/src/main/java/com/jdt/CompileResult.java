package com.jdt;

public class CompileResult {
    private boolean success;
    private String output;
    private int errorCount;
    private String errorLogPath;

    public CompileResult(boolean success, String output, int errorCount, String errorLogPath) {
        this.success = success;
        this.output = output;
        this.errorCount = errorCount;
        this.errorLogPath = errorLogPath;
    }

    public boolean isSuccess() {
        return success;
    }

    public void setSuccess(boolean success) {
        this.success = success;
    }

    public String getOutput() {
        return output;
    }

    public void setOutput(String output) {
        this.output = output;
    }

    public int getErrorCount() {
        return errorCount;
    }

    public void setErrorCount(int errorCount) {
        this.errorCount = errorCount;
    }

    public String getErrorLogPath() {
        return errorLogPath;
    }

    public void setErrorLogPath(String errorLogPath) {
        this.errorLogPath = errorLogPath;
    }
}
