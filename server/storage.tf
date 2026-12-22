resource "aws_s3_bucket" "documents" {
<<<<<<< HEAD
  bucket_prefix = "bala-dharmaraju-claimdesk-documents-"

  tags = {
    Owner   = "Bala Dharmaraju"
=======
  bucket_prefix = "claimdesk-documents-"

  tags = {
>>>>>>> upstream/main
    purpose = "claim documents"
  }
}

output "documents_bucket" {
  description = "Name of the bucket for claim documents"
  value       = aws_s3_bucket.documents.bucket
<<<<<<< HEAD
}
=======
}
>>>>>>> upstream/main
