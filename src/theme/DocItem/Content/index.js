import React from 'react';
import Content from '@theme-original/DocItem/Content';
import {useDoc} from '@docusaurus/plugin-content-docs/client';
import SpecStatus from '../../../components/SpecStatus';
import ArchiveNotice from '../../../components/ArchiveNotice';
export default function DocContent(props) {
  const {frontMatter, metadata} = useDoc();
  return (
    <>
      {frontMatter.archived === true && (
        <ArchiveNotice date={frontMatter.archived_date} />
      )}
      {!frontMatter.archived && <SpecStatus permalink={metadata.permalink} />}
      <Content {...props} />
    </>
  );
}
