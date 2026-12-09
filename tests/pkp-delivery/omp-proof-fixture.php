<?php

// Runs only inside the disposable OMP integration container.
use APP\core\Application;
use APP\facades\Repo;
use APP\submission\Submission;
use PKP\cliTool\CommandLineTool;
use PKP\submissionFile\SubmissionFile;

require __DIR__ . '/bootstrap.php';

final class OmiSpec230Fixture extends CommandLineTool
{
    public function execute(): void
    {
        [$action, $contextId, $submissionId] = $this->argv;
        $contextId = (int)$contextId;
        $submissionId = (int)$submissionId;
        $press = Application::getContextDAO()->getByPath('omi-e2e');
        $submission = Repo::submission()->get($submissionId);
        $publication = $submission?->getCurrentPublication();
        if (!$press || (int)$press->getId() !== $contextId || !$publication ||
            (int)$submission->getData('contextId') !== $contextId ||
            (int)$publication->getData('status') !== Submission::STATUS_QUEUED) {
            throw new RuntimeException('Expected an unpublished monograph in the disposable test press.');
        }
        $publicationId = (int)$publication->getId();
        $formats = Application::getRepresentationDAO()->getByPublicationId($publicationId, $contextId);
        if ($action === 'prepare') {
            if ((int)$submission->getData('stageId') !== WORKFLOW_STAGE_ID_EXTERNAL_REVIEW) {
                throw new RuntimeException('Expected the fresh review fixture.');
            }
            foreach ($formats as $format) {
                throw new RuntimeException('Expected a monograph without publication formats.');
            }
            Repo::submission()->edit($submission, ['stageId' => WORKFLOW_STAGE_ID_PRODUCTION]);
            $result = ['submissionId' => $submissionId, 'publicationId' => $publicationId, 'expectedContextId' => $contextId];
        } elseif ($action === 'verify' && (int)($this->argv[3] ?? 0) === $publicationId) {
            $result = [];
            $formatCount = 0;
            foreach ($formats as $format) {
                $formatCount++;
                if ($format->getPhysicalFormat() || $format->getIsApproved() || $format->getIsAvailable()) {
                    throw new RuntimeException('Expected an unapproved, unavailable digital publication format.');
                }
                $formatId = (int)$format->getId();
                $proofs = Repo::submissionFile()->getCollector()
                    ->filterBySubmissionIds([$submissionId])
                    ->filterByFileStages([SubmissionFile::SUBMISSION_FILE_PROOF])
                    ->filterByAssoc(Application::ASSOC_TYPE_PUBLICATION_FORMAT, [$formatId])
                    ->getMany();
                foreach ($proofs as $proof) {
                    if ($proof->getData('chapterId') || $proof->getData('viewable')) {
                        throw new RuntimeException('Expected a non-viewable whole-publication proof.');
                    }
                    $result[] = ['publicationFormatId' => $formatId, 'submissionFileId' => (int)$proof->getId()];
                }
            }
            if ($formatCount !== 2) {
                throw new RuntimeException('Expected separate print and interactive publication formats after retry.');
            }
        } else {
            throw new RuntimeException('Unknown fixture action or changed publication.');
        }
        echo json_encode($result, JSON_THROW_ON_ERROR), PHP_EOL;
    }
}

(new OmiSpec230Fixture($argv))->execute();
