import sys
import os
# Dynamically add project root to python path to resolve absolute imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import unittest
from unittest.mock import patch
from src.workflows.Research.ResearchWorkflow import Document, reduce_docs, research_graph

class TestResearchWorkflow(unittest.TestCase):
    def test_reduce_docs(self):
        """Verify that the reducer merges documents correctly by URL and keeps higher scores."""
        doc1 = Document(url="http://example.com/a", title="Article A", content="Original content", score=0.5)
        doc2 = Document(url="http://example.com/b", title="Article B", content="Other content", score=0.8)
        
        # Case 1: Merge different URLs (both should exist)
        merged = reduce_docs([doc1], [doc2])
        self.assertEqual(len(merged), 2)
        
        # Case 2: Merge duplicate URL with lower score (should keep original)
        doc_low_score = Document(url="http://example.com/a", title="Article A", content="Newer but worse", score=0.2)
        merged = reduce_docs([doc1], [doc_low_score])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0].score, 0.5)
        self.assertEqual(merged[0].content, "Original content")
        
        # Case 3: Merge duplicate URL with higher score (should overwrite)
        doc_high_score = Document(url="http://example.com/a", title="Article A Updated", content="Newer and better", score=0.95)
        merged = reduce_docs([doc1], [doc_high_score])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0].score, 0.95)
        self.assertEqual(merged[0].content, "Newer and better")

    @patch("src.workflows.Research.ResearchWorkflow.search")
    @patch("src.workflows.Research.ResearchWorkflow.extract")
    def test_research_graph_execution(self, mock_extract, mock_search):
        """Test the complete research stategraph workflow in isolation using mocked API calls."""
        # Mock Tavily search returns
        mock_search.return_value = [
            {"url": "http://test.com/1", "title": "Doc 1", "score": 0.9},
            {"url": "http://test.com/2", "title": "Doc 2", "score": 0.4}
        ]
        # Mock extraction based on input url
        mock_extract.side_effect = lambda url: f"Parsed content of {url}"
        
        # Execute the graph
        inputs = {"original_query": "artificial intelligence"}
        outputs = research_graph.invoke(inputs)
        
        # Verify graph state updates
        self.assertEqual(outputs["original_query"], "artificial intelligence")
        self.assertEqual(len(outputs["retrieved_documents"]), 2)
        
        doc1 = outputs["retrieved_documents"][0]
        self.assertEqual(doc1.url, "http://test.com/1")
        self.assertEqual(doc1.content, "Parsed content of http://test.com/1")
        self.assertEqual(doc1.score, 0.9)
        
        # Verify mocks were called correctly
        mock_search.assert_called_once_with("artificial intelligence")
        self.assertEqual(mock_extract.call_count, 2)
