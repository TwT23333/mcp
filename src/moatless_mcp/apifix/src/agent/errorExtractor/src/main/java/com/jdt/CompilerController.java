package com.jdt;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class CompilerController {

    @Autowired
    private CompilerService compilerService;

    @PostMapping("/compile")
    public CompileResult compile(@RequestBody CompileRequest request) {
        return compilerService.compileProject(request.getProjectName(), request.getVersion());
    }
}
