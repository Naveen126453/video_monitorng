package com.example.videoviewer.repository;

import com.example.videoviewer.model.FrameDocument;
import org.springframework.data.mongodb.repository.MongoRepository;

public interface FrameRepository extends MongoRepository<FrameDocument, String> {
}
