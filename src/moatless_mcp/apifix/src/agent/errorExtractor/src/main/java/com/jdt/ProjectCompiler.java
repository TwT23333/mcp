package com.jdt;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.PrintWriter;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.List;

import org.eclipse.jdt.core.compiler.batch.*;

public class ProjectCompiler {
    public static void main(String[] args) {
        String basePath = "/home/apifix/agent/test";
        String projectName = "greplin-lucene-utils"; // 默认项目名
        String version = "old"; // 默认为old
        // 解析参数，允许通过--version=new或old指定，以及--projectName=xxx指定项目名
        for (String arg : args) {
            if (arg.startsWith("--version=")) {
                String v = arg.substring("--version=".length());
                if (v.equals("new") || v.equals("old")) {
                    version = v;
                }
            } else if (arg.startsWith("--projectName=")) {
                String p = arg.substring("--projectName=".length());
                if (!p.isEmpty()) {
                    projectName = p;
                }
            }
        }
        String path = basePath+"/sourceCode/"+projectName;
        File sourceDir = new File(path);
        List<String> sourceFiles = new ArrayList<>();
        collectJavaFiles(sourceDir, sourceFiles);

        if (sourceFiles.isEmpty()) {
            System.out.println("没有找到任何 Java 源文件。");
            return;
        }

        // 自动收集依赖jar包
        String depBase = basePath + "/dependencies/" + projectName;
        List<String> jarPaths = new ArrayList<>();
        collectJarFiles(new File(depBase + "/common"), jarPaths);
        collectJarFiles(new File(depBase + "/" + version), jarPaths);
        
        // 如果依赖目录为空，尝试从项目的 pom.xml 解析依赖
        if (jarPaths.isEmpty()) {
            System.out.println("依赖目录为空，尝试从项目 pom.xml 解析依赖...");
            // 这里可以添加解析 pom.xml 的逻辑
            // 但为了保持简单，我们继续使用现有的依赖收集方式
        }
        
        String classpath = System.getProperty("java.class.path");
        for (String jar : jarPaths) {
            classpath += File.pathSeparator + jar;
        }

        // 编译器选项：
        // -classpath 指定编译时的类路径
        // -d 指定字节码输出目录（这里指定为 bin 目录）
        // -sourcepath 指定源码根目录，方便解析相互依赖的类型
        // -proceedOnError 即使有错误也继续编译所有文件
        String[] compilerOptions = new String[] {
            "-classpath", classpath,
            "-d", basePath+"/compileResults", // 指定输出目录（请确保该目录存在或编译器有权限创建）
            "-sourcepath", sourceDir.getAbsolutePath(),
            "-proceedOnError"
        };

        // 将所有源文件路径转换为数组
        String[] filesArray = sourceFiles.toArray(new String[0]);

        // 拼接所有编译器参数到一个命令行字符串中
        StringBuilder cmd = new StringBuilder();
        for (String option : compilerOptions) {
            cmd.append(option).append(" ");
        }
        for (String file : filesArray) {
            cmd.append(file).append(" ");
        }

        // 使用 ByteArrayOutputStream 捕获编译器的输出信息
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
        System.out.println("compile success: " + success);
        // System.out.println("compiler output:\n" + compilerOutput);
        
        // 统计输出中的编译错误数（这里简单地按包含 "error:" 的行数进行统计）
        countErrors(projectName, compilerOutput);
    }
    
    // 递归遍历指定目录下的所有 .java 文件
    private static void collectJavaFiles(File dir, List<String> fileList) {
        if (!dir.exists()) {
            System.out.println("目录不存在: " + dir.getAbsolutePath());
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
    
    // 递归遍历指定目录下的所有 .jar 文件
    private static void collectJarFiles(File dir, List<String> jarList) {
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
    
    // 简单统计编译器输出中包含错误信息的行数（根据编译器输出格式可能需要调整）
    private static void countErrors(String projectName, String compilerOutput) {
        int count = 0;
        String[] parts = compilerOutput.split("(?m)^----------\\s*$");
        List<String> lines = new ArrayList<>();
        for (String part : parts) {
            String trimmed = part.trim();
            if (!trimmed.isEmpty()) {
                lines.add(trimmed);
            }
        }
        List<String> errors = lines.stream().filter(line -> line.contains("ERROR")).toList();
        count = errors.size();
        // System.out.println("errors: ");
        // for (String error : errors) {
        //     System.out.println(error);
        // }
        System.out.println("error count: " + count);

        // 将编译output写入log文件
        try {
            LocalDateTime now = LocalDateTime.now();
            DateTimeFormatter formatter = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");
            String formattedDateTime = now.format(formatter);

            // 获取basePath
            String basePath = "/home/apifix/agent/test";
            String logDirPath = basePath + "/errors/" + projectName;
            File logDir = new File(logDirPath);
            if (!logDir.exists()) {
                logDir.mkdirs();
            }
            String logName = projectName + "_" + formattedDateTime + ".log";
            File logFile = new File(logDir, logName);
            logFile.createNewFile();
            PrintWriter logWriter = new PrintWriter(logFile);
            String output = "------\n";
            for (String error: errors){
                output += error + "\n" + "------\n";
            }
            logWriter.println(output);
            logWriter.close();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

}
