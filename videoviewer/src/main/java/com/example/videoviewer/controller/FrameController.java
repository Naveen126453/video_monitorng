package com.example.videoviewer.controller;

import com.example.videoviewer.model.FrameDocument;
import com.example.videoviewer.repository.FrameRepository;
import org.bson.types.Binary;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.util.Date;
import java.util.List;

@RestController
public class FrameController {

    @Autowired
    private FrameRepository frameRepository;

    @PostMapping("/upload")
    public String uploadFrame(@RequestParam("event") String event,
                              @RequestParam("file") MultipartFile file) throws Exception {
        FrameDocument frame = new FrameDocument();
        frame.setEvent(event);
        frame.setTimestamp(new Date());
        frame.setFrame(new Binary(file.getBytes()));
        FrameDocument saved = frameRepository.save(frame);
        return "Saved with ID: " + saved.getId();
    }

    @GetMapping("/frames")
    public List<FrameDocument> getAllFramesMetadata() {
        return frameRepository.findAll();
    }

    @GetMapping("/frames/{id}/image")
    public ResponseEntity<ByteArrayResource> getFrameImage(@PathVariable String id) {
        FrameDocument frame = frameRepository.findById(id).orElse(null);
        if (frame == null) return ResponseEntity.notFound().build();

        ByteArrayResource resource = new ByteArrayResource(frame.getFrame().getData());
        return ResponseEntity.ok()
                .contentType(MediaType.IMAGE_JPEG)
                .body(resource);
    }
}
