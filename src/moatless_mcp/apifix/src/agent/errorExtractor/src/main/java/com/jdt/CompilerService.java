package com.jdt;

import org.eclipse.jdt.core.compiler.batch.BatchCompiler;
import org.springframework.stereotype.Service;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.PrintWriter;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class CompilerService {

    public CompileResult compileProject(String projectName, String version) {
        String basePath = "../test";
        String path = basePath + "/sourceCode/" + projectName;
        File sourceDir = new File(path);
        List<String> sourceFiles = new ArrayList<>();
        
        // 首先尝试在项目根目录查找Java文件
        collectJavaFiles(sourceDir, sourceFiles);
        
        // 如果没有找到，尝试在src/main/java目录查找
        if (sourceFiles.isEmpty()) {
            File srcMainJava = new File(sourceDir, "src/main/java");
            if (srcMainJava.exists()) {
                collectJavaFiles(srcMainJava, sourceFiles);
            }
        }

        if (sourceFiles.isEmpty()) {
            return new CompileResult(false, "No Java source files found in " + path + " or " + path + "/src/main/java", 0, "");
        }

        String depBase = basePath + "/dependencies/" + projectName;
        List<String> jarPaths = new ArrayList<>();
        collectJarFiles(new File(depBase + "/common"), jarPaths);
        collectJarFiles(new File(depBase + "/" + version), jarPaths);

        String classpath = System.getProperty("java.class.path");
        for (String jar : jarPaths) {
            classpath += File.pathSeparator + jar;
        }

        String[] compilerOptions = new String[]{
                "-classpath", classpath,
                "-d", basePath + "/compileResults",
                "-sourcepath", sourceDir.getAbsolutePath(),
                "-proceedOnError"
        };

        String[] filesArray = sourceFiles.toArray(new String[0]);

        StringBuilder cmd = new StringBuilder();
        for (String option : compilerOptions) {
            cmd.append(option).append(" ");
        }
        for (String file : filesArray) {
            cmd.append(file).append(" ");
        }

        ByteArrayOutputStream output = new ByteArrayOutputStream();
        PrintWriter outWriter = new PrintWriter(output);
        PrintWriter errWriter = new PrintWriter(output);

        boolean success = BatchCompiler.compile(
                cmd.toString(),
                outWriter,
                errWriter,
                null
        );

        outWriter.flush();
        String compilerOutput = output.toString();

        return processCompilerOutput(projectName, compilerOutput, success);
    }

    private void collectJavaFiles(File dir, List<String> fileList) {
        if (!dir.exists()) {
            return;
        }
        File[] files = dir.listFiles();
        if (files == null) {
            return;
        }
        for (File file : files) {
            if (file.isDirectory()) {
                collectJavaFiles(file, fileList);
            } else if (file.getName().endsWith(".java")) {
                fileList.add(file.getAbsolutePath());
            }
        }
    }

    private void collectJarFiles(File dir, List<String> jarList) {
        if (dir == null || !dir.exists()) {
            return;
        }
        File[] files = dir.listFiles();
        if (files == null) {
            return;
        }
        for (File file : files) {
            if (file.isDirectory()) {
                collectJarFiles(file, jarList);
            } else if (file.getName().endsWith(".jar")) {
                jarList.add(file.getAbsolutePath());
            }
        }
    }

    private CompileResult processCompilerOutput(String projectName, String compilerOutput, boolean success) {
        String[] parts = compilerOutput.split("(?m)^----------\s*$");
        List<String> lines = new ArrayList<>();
        for (String part : parts) {
            String trimmed = part.trim();
            if (!trimmed.isEmpty()) {
                lines.add(trimmed);
            }
        }
        List<String> errors = lines.stream().filter(line -> line.contains("ERROR")).collect(Collectors.toList());
        int errorCount = errors.size();

        String errorLog = "";
        if (errorCount > 0) {
            errorLog = saveErrorLog(projectName, errors);
        }

        return new CompileResult(success, compilerOutput, errorCount, errorLog);
    }

    private String saveErrorLog(String projectName, List<String> errors) {
        try {
            LocalDateTime now = LocalDateTime.now();
            DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd_HH-mm-ss");
            String formattedDateTime = now.format(formatter);

            String basePath = "../test";
            String logDirPath = basePath + "/errors/" + projectName;
            File logDir = new File(logDirPath);
            if (!logDir.exists()) {
                logDir.mkdirs();
            }
            String logName = projectName + "_" + formattedDateTime + ".log";
            File logFile = new File(logDir, logName);
            logFile.createNewFile();
            PrintWriter logWriter = new PrintWriter(logFile);
            StringBuilder errorContent = new StringBuilder();
            for (String error : errors) {
                errorContent.append(error).append("\n------\n");
            }
            logWriter.println(errorContent.toString());
            logWriter.close();
            return logFile.getAbsolutePath();
        } catch (Exception e) {
            e.printStackTrace();
            return "Failed to save error log.";
        }
    }
}
